#!/usr/bin/env python3
"""Static validation for the branching/deployment simulation repository.

This script validates configuration shape and simulation safety only.
It never builds, publishes, or deploys an artifact.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML loader that rejects duplicate mapping keys."""


def _construct_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False):
    loader.flatten_mapping(node)
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"duplicate YAML key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    require(isinstance(value, dict), f"{path}: top-level JSON value must be an object")
    return value


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.load(handle, Loader=UniqueKeyLoader)
    require(isinstance(value, dict), f"{path}: top-level YAML value must be an object")
    return value


def validate_environment(path: Path, expected_environment: str) -> set[str]:
    config = load_yaml(path)
    require(config.get("environment") == expected_environment,
            f"{path}: environment must be {expected_environment}")
    require(config.get("simulation") is True,
            f"{path}: simulation must remain true in this phase")

    image = config.get("image")
    require(isinstance(image, dict), f"{path}: image must be an object")
    repository = image.get("repository")
    require(isinstance(repository, str) and repository.endswith(".invalid/aavacations"),
            f"{path}: repository must remain a non-routable .invalid simulation value")
    digest = image.get("digest")
    require(isinstance(digest, str) and digest.startswith("sha256:SIMULATED_"),
            f"{path}: digest must be an explicitly simulated digest")
    require(isinstance(image.get("tag"), str) and image["tag"],
            f"{path}: image.tag must be a non-empty string")

    resources = config.get("resources")
    require(isinstance(resources, dict), f"{path}: resources must be an object")
    require(isinstance(resources.get("replicas"), int) and resources["replicas"] > 0,
            f"{path}: resources.replicas must be a positive integer")
    require(isinstance(resources.get("cpu"), str) and resources["cpu"],
            f"{path}: resources.cpu must be a non-empty string")
    require(isinstance(resources.get("memory"), str) and resources["memory"],
            f"{path}: resources.memory must be a non-empty string")

    deployment = config.get("deployment")
    require(isinstance(deployment, dict), f"{path}: deployment must be an object")
    namespace = deployment.get("namespace")
    require(isinstance(namespace, str) and namespace.endswith("-simulated"),
            f"{path}: namespace must end with '-simulated'")

    features = config.get("features")
    require(isinstance(features, dict) and features,
            f"{path}: features must be a non-empty mapping")
    require(all(isinstance(k, str) and isinstance(v, bool) for k, v in features.items()),
            f"{path}: feature flags must map string keys to boolean values")
    return set(features)


def main() -> int:
    try:
        stage_features = validate_environment(
            ROOT / "deployment/non-prod.yaml", "STAGE"
        )
        prod_features = validate_environment(
            ROOT / "deployment/prod.yaml", "PRODUCTION"
        )
        require(stage_features == prod_features,
                "Stage and Production must declare the same feature keys")

        ledger = load_json(ROOT / "release-management/deployment-ledger.json")
        require(ledger.get("schema_version") == 1, "deployment ledger schema_version must be 1")
        require(ledger.get("mode") == "SIMULATION", "deployment ledger mode must be SIMULATION")
        require(isinstance(ledger.get("events"), list), "deployment ledger events must be an array")
        state = ledger.get("state")
        require(isinstance(state, dict), "deployment ledger state must be an object")
        expected_state_keys = {
            "last_attempted_stage_deployment_id",
            "last_successful_stage_deployment_id",
            "last_attempted_production_deployment_id",
            "last_successful_production_deployment_id",
        }
        require(expected_state_keys.issubset(state),
                "deployment ledger is missing one or more required state keys")

        manifest = load_json(ROOT / "release-management/feature-manifest.json")
        require(manifest.get("schema_version") == 1, "feature manifest schema_version must be 1")
        require(manifest.get("mode") == "SIMULATION", "feature manifest mode must be SIMULATION")
        features = manifest.get("features")
        require(isinstance(features, list), "feature manifest features must be an array")
        keys = []
        for feature in features:
            require(isinstance(feature, dict), "each feature manifest entry must be an object")
            key = feature.get("feature_key")
            require(isinstance(key, str) and key, "each feature must have a feature_key")
            require(isinstance(feature.get("default_enabled"), bool),
                    f"{key}: default_enabled must be boolean")
            keys.append(key)
        require(len(keys) == len(set(keys)), "feature manifest contains duplicate feature_key values")
        require(set(keys) == stage_features,
                "feature manifest keys must match Stage and Production feature flags")

        print("PASS: Stage YAML structure and simulation safety")
        print("PASS: Production YAML structure and simulation safety")
        print("PASS: Stage/Production feature flag key parity")
        print("PASS: Deployment ledger JSON structure")
        print("PASS: Feature manifest JSON structure and key parity")
        print("PASS: Simulation-only safeguards; no deployment actions executed")
        return 0
    except (OSError, json.JSONDecodeError, yaml.YAMLError, ValueError, TypeError) as exc:
        print(f"VALIDATION FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
