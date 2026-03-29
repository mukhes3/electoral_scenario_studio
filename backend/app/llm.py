from __future__ import annotations

import json
from copy import deepcopy
from typing import Any

from pydantic import ValidationError

from openai import OpenAI

from app.config import settings
from app.models import ScenarioResponse, StudioScenario
from app.prompts import SYSTEM_PROMPT, build_generate_prompt, build_refine_prompt


class MissingAPIKeyError(RuntimeError):
    """Raised when a request needs OpenAI but no API key is configured."""


def _clip(value: Any, lower: float, upper: float, fallback: float) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        numeric = fallback
    return min(max(numeric, lower), upper)


def _repair_scenario_payload(payload: dict[str, Any]) -> dict[str, Any]:
    repaired = deepcopy(payload)

    repaired.setdefault("dim_names", ["economic (left-right)", "social (libertarian-authoritarian)"])
    repaired.setdefault("n_voters", 5000)
    repaired.setdefault("plot_title", repaired.get("name"))
    repaired.setdefault("bounds_note", None)
    repaired.setdefault("version", "v1")

    clusters = repaired.get("clusters")
    if isinstance(clusters, list) and clusters:
        total_weight = 0.0
        for cluster in clusters:
            if not isinstance(cluster, dict):
                continue
            center = cluster.setdefault("center", {})
            covariance = cluster.setdefault("covariance", {})

            center["x"] = _clip(center.get("x"), 0.0, 1.0, 0.5)
            center["y"] = _clip(center.get("y"), 0.0, 1.0, 0.5)
            covariance["xx"] = _clip(covariance.get("xx"), 1e-6, 0.25, 0.02)
            covariance["xy"] = _clip(covariance.get("xy"), -0.25, 0.25, 0.0)
            covariance["yy"] = _clip(covariance.get("yy"), 1e-6, 0.25, 0.02)
            cluster.setdefault("color", "#5B8DEF")
            cluster.setdefault("note", None)

            weight = _clip(cluster.get("weight"), 1e-6, 1.0, 0.1)
            cluster["weight"] = weight
            total_weight += weight

        if total_weight > 0:
            for cluster in clusters:
                if isinstance(cluster, dict):
                    cluster["weight"] = cluster["weight"] / total_weight

    candidates = repaired.get("candidates")
    if isinstance(candidates, list):
        for candidate in candidates:
            if not isinstance(candidate, dict):
                continue
            position = candidate.setdefault("position", {})
            position["x"] = _clip(position.get("x"), 0.0, 1.0, 0.5)
            position["y"] = _clip(position.get("y"), 0.0, 1.0, 0.5)
            candidate.setdefault("color", "#E76F51")
            candidate.setdefault("party", None)
            candidate.setdefault("note", None)

    return repaired


def _normalize_schema_for_openai(schema: dict) -> dict:
    normalized = deepcopy(schema)

    def visit(node: object) -> None:
        if isinstance(node, dict):
            node.pop("default", None)

            if node.get("type") == "object" and "properties" in node:
                properties = node["properties"]
                node["additionalProperties"] = False
                node["required"] = list(properties.keys())
                for child in properties.values():
                    visit(child)

            if "$defs" in node:
                for child in node["$defs"].values():
                    visit(child)

            if "items" in node:
                visit(node["items"])

            if "anyOf" in node:
                for child in node["anyOf"]:
                    visit(child)

            if "allOf" in node:
                for child in node["allOf"]:
                    visit(child)

        elif isinstance(node, list):
            for child in node:
                visit(child)

    visit(normalized)
    return normalized


def _client() -> OpenAI:
    if not settings.openai_api_key:
        raise MissingAPIKeyError("OPENAI_API_KEY is not configured.")
    return OpenAI(api_key=settings.openai_api_key)


def _request_scenario_json(client: OpenAI, prompt: str) -> str:
    schema = _normalize_schema_for_openai(StudioScenario.model_json_schema())

    response = client.responses.create(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": "studio_scenario",
                "strict": True,
                "schema": schema,
            }
        },
    )
    return response.output_text


def _generate_structured_response(prompt: str, max_attempts: int = 3) -> ScenarioResponse:
    client = _client()
    attempt_prompt = prompt
    last_error: Exception | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            raw_json = _request_scenario_json(client, attempt_prompt)
            scenario = StudioScenario.model_validate(
                _repair_scenario_payload(json.loads(raw_json))
            )
            return ScenarioResponse(
                scenario=scenario,
                rationale="Generated with the configured OpenAI model and validated against the studio schema.",
            )
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc
            if attempt == max_attempts:
                break
            attempt_prompt = (
                f"{prompt}\n\n"
                "The previous response did not satisfy validation. "
                "Return a complete corrected scenario JSON object. "
                f"Validation issue: {exc}"
            )

    raise RuntimeError(f"Structured scenario generation failed after {max_attempts} attempts: {last_error}")


def generate_scenario(user_prompt: str) -> ScenarioResponse:
    return _generate_structured_response(build_generate_prompt(user_prompt))


def refine_scenario(scenario: StudioScenario, instruction: str) -> ScenarioResponse:
    scenario_json = scenario.model_dump_json(indent=2)
    return _generate_structured_response(build_refine_prompt(scenario_json, instruction))
