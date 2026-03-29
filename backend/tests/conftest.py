from __future__ import annotations

import pytest

from app.models import StudioScenario


@pytest.fixture
def sample_scenario() -> StudioScenario:
    return StudioScenario.model_validate(
        {
            "name": "Test Scenario",
            "description": "A compact two-cluster scenario for tests.",
            "dim_names": [
                "economic (left-right)",
                "social (libertarian-authoritarian)",
            ],
            "n_voters": 1200,
            "clusters": [
                {
                    "label": "Center-left",
                    "weight": 0.55,
                    "center": {"x": 0.4, "y": 0.45},
                    "covariance": {"xx": 0.02, "xy": 0.005, "yy": 0.02},
                    "color": "#5B8DEF",
                },
                {
                    "label": "Center-right",
                    "weight": 0.45,
                    "center": {"x": 0.66, "y": 0.56},
                    "covariance": {"xx": 0.025, "xy": -0.004, "yy": 0.018},
                    "color": "#E9A03B",
                },
            ],
            "candidates": [
                {
                    "name": "Progressive",
                    "position": {"x": 0.32, "y": 0.4},
                    "color": "#3A86FF",
                },
                {
                    "name": "Centrist",
                    "position": {"x": 0.5, "y": 0.5},
                    "color": "#2A9D8F",
                },
                {
                    "name": "Conservative",
                    "position": {"x": 0.76, "y": 0.62},
                    "color": "#E76F51",
                },
            ],
            "plot_title": "Test Scenario",
            "bounds_note": None,
            "version": "v1",
        }
    )

