from __future__ import annotations

import json

from pydantic import ValidationError

from app.llm import _generate_structured_response, _normalize_schema_for_openai, _repair_scenario_payload
from app.models import StudioScenario


def test_normalize_schema_for_openai_forbids_extra_keys_and_requires_all_properties() -> None:
    schema = _normalize_schema_for_openai(StudioScenario.model_json_schema())

    assert schema["type"] == "object"
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"].keys())

    candidate_schema = schema["$defs"]["Candidate"]
    assert candidate_schema["additionalProperties"] is False
    assert set(candidate_schema["required"]) == set(candidate_schema["properties"].keys())


def test_normalize_schema_for_openai_removes_defaults() -> None:
    schema = _normalize_schema_for_openai(StudioScenario.model_json_schema())

    assert "default" not in schema
    assert "default" not in schema["$defs"]["Candidate"]["properties"]["color"]
    assert "default" not in schema["properties"]["version"]


def test_repair_scenario_payload_normalizes_weights_and_defaults() -> None:
    repaired = _repair_scenario_payload(
        {
            "name": "Repair Me",
            "description": "Scenario for repair testing.",
            "clusters": [
                {
                    "label": "A",
                    "weight": 0.7,
                    "center": {"x": 1.2, "y": -0.2},
                    "covariance": {"xx": 0.5, "xy": 0.4, "yy": -0.1},
                },
                {
                    "label": "B",
                    "weight": 0.7,
                    "center": {"x": 0.4, "y": 0.6},
                    "covariance": {"xx": 0.02, "xy": 0.0, "yy": 0.03},
                },
            ],
            "candidates": [
                {
                    "name": "C1",
                    "position": {"x": -0.3, "y": 2.0},
                },
                {
                    "name": "C2",
                    "position": {"x": 0.5, "y": 0.5},
                },
            ],
        }
    )

    weights = [cluster["weight"] for cluster in repaired["clusters"]]
    assert abs(sum(weights) - 1.0) < 1e-9
    assert repaired["clusters"][0]["center"]["x"] == 1.0
    assert repaired["clusters"][0]["center"]["y"] == 0.0
    assert repaired["candidates"][0]["position"]["x"] == 0.0
    assert repaired["candidates"][0]["position"]["y"] == 1.0
    assert repaired["clusters"][0]["color"] == "#5B8DEF"
    assert repaired["candidates"][0]["color"] == "#E76F51"


def test_generate_structured_response_retries_after_validation_failure(monkeypatch, sample_scenario) -> None:
    payload = sample_scenario.model_dump(mode="json")
    bad_payload = json.loads(json.dumps(payload))
    bad_payload["dim_names"] = ["economic", "social", "foreign policy"]

    responses = [
        json.dumps(bad_payload),
        json.dumps(payload),
    ]

    def fake_request(_client, prompt: str) -> str:
        assert "Validation issue" in prompt or prompt.startswith("Create")
        return responses.pop(0)

    monkeypatch.setattr("app.llm._client", lambda: object())
    monkeypatch.setattr("app.llm._request_scenario_json", fake_request)

    result = _generate_structured_response("Create a scenario.")

    assert result.scenario.name == sample_scenario.name
    assert len(responses) == 0
