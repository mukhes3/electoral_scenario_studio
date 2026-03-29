from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.llm import MissingAPIKeyError, generate_scenario, refine_scenario
from app.models import (
    GenerateScenarioRequest,
    RefineScenarioRequest,
    RenderRequest,
    RenderResponse,
    ScenarioResponse,
)
from app.render import render_scenario_png_base64

app = FastAPI(title="electoral_scenario_studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "openai_configured": bool(settings.openai_api_key),
    }


@app.post("/api/scenarios/generate", response_model=ScenarioResponse)
def generate(request: GenerateScenarioRequest) -> ScenarioResponse:
    try:
        return generate_scenario(request.prompt)
    except MissingAPIKeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Scenario generation failed: {exc}") from exc


@app.post("/api/scenarios/refine", response_model=ScenarioResponse)
def refine(request: RefineScenarioRequest) -> ScenarioResponse:
    try:
        return refine_scenario(request.scenario, request.instruction)
    except MissingAPIKeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Scenario refinement failed: {exc}") from exc


@app.post("/api/render", response_model=RenderResponse)
def render(request: RenderRequest) -> RenderResponse:
    try:
        return RenderResponse(image_base64=render_scenario_png_base64(request.scenario))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Scenario rendering failed: {exc}") from exc

