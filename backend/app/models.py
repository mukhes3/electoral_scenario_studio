from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SpatialPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)


class Covariance2D(BaseModel):
    model_config = ConfigDict(extra="forbid")

    xx: float = Field(gt=0.0, le=0.25)
    xy: float = Field(ge=-0.25, le=0.25)
    yy: float = Field(gt=0.0, le=0.25)


class ElectorateCluster(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    weight: float = Field(gt=0.0, le=1.0)
    center: SpatialPoint
    covariance: Covariance2D
    color: str = Field(default="#5B8DEF")
    note: str | None = None


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    position: SpatialPoint
    color: str = Field(default="#E76F51")
    party: str | None = None
    note: str | None = None


class StudioScenario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    dim_names: list[str] = Field(
        default_factory=lambda: ["economic (left-right)", "social (libertarian-authoritarian)"]
    )
    n_voters: int = Field(default=5000, ge=100, le=100000)
    clusters: list[ElectorateCluster] = Field(min_length=1)
    candidates: list[Candidate] = Field(min_length=2)
    plot_title: str | None = None
    bounds_note: str | None = None
    version: Literal["v1"] = "v1"

    @field_validator("dim_names")
    @classmethod
    def validate_dim_names(cls, value: list[str]) -> list[str]:
        if len(value) != 2:
            raise ValueError("Studio scenarios are 2D only in v1.")
        return value

    @model_validator(mode="after")
    def validate_cluster_weights(self) -> "StudioScenario":
        total = sum(cluster.weight for cluster in self.clusters)
        if not 0.999 <= total <= 1.001:
            raise ValueError("Cluster weights must sum to 1.0.")
        return self


class GenerateScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(min_length=10)


class RefineScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instruction: str = Field(min_length=3)
    scenario: StudioScenario


class RenderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: StudioScenario


class ScenarioResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: StudioScenario
    rationale: str


class RenderResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image_base64: str
