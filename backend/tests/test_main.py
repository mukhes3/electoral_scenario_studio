from __future__ import annotations

from fastapi.testclient import TestClient

from app import main
from app.llm import MissingAPIKeyError
from app.models import ScenarioResponse


def test_health_endpoint_reports_status() -> None:
    client = TestClient(main.app)

    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert isinstance(payload["openai_configured"], bool)


def test_generate_endpoint_returns_mocked_scenario(monkeypatch, sample_scenario) -> None:
    client = TestClient(main.app)

    def fake_generate(prompt: str) -> ScenarioResponse:
        assert "urban" in prompt
        return ScenarioResponse(
            scenario=sample_scenario,
            rationale="Mocked generation response.",
        )

    monkeypatch.setattr(main, "generate_scenario", fake_generate)

    response = client.post(
        "/api/scenarios/generate",
        json={"prompt": "Create an urban vs suburban electorate."},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["scenario"]["name"] == sample_scenario.name
    assert payload["rationale"] == "Mocked generation response."


def test_generate_endpoint_surfaces_missing_api_key(monkeypatch) -> None:
    client = TestClient(main.app)

    def fake_generate(prompt: str) -> ScenarioResponse:
        raise MissingAPIKeyError("OPENAI_API_KEY is not configured.")

    monkeypatch.setattr(main, "generate_scenario", fake_generate)

    response = client.post(
        "/api/scenarios/generate",
        json={"prompt": "Create an urban vs suburban electorate."},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "OPENAI_API_KEY is not configured."


def test_refine_endpoint_returns_mocked_scenario(monkeypatch, sample_scenario) -> None:
    client = TestClient(main.app)

    def fake_refine(scenario, instruction: str) -> ScenarioResponse:
        assert scenario.name == sample_scenario.name
        assert "larger" in instruction
        return ScenarioResponse(
            scenario=sample_scenario,
            rationale="Mocked refinement response.",
        )

    monkeypatch.setattr(main, "refine_scenario", fake_refine)

    response = client.post(
        "/api/scenarios/refine",
        json={
            "scenario": sample_scenario.model_dump(mode="json"),
            "instruction": "Make the center-left cluster larger.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["scenario"]["name"] == sample_scenario.name
    assert payload["rationale"] == "Mocked refinement response."


def test_render_endpoint_returns_image(sample_scenario) -> None:
    client = TestClient(main.app)

    response = client.post(
        "/api/render",
        json={"scenario": sample_scenario.model_dump(mode="json")},
    )

    assert response.status_code == 200
    assert len(response.json()["image_base64"]) > 1000
