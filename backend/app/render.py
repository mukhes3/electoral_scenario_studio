from __future__ import annotations

import base64
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import pyplot as plt

from electoral_sim.candidates import from_config as candidates_from_config
from electoral_sim.electorate import from_config as electorate_from_config
from electoral_sim.utils.viz_electorate import plot_electorate

from app.models import StudioScenario


def _to_simulator_config(scenario: StudioScenario) -> dict:
    return {
        "name": scenario.name,
        "description": scenario.description,
        "n_dims": 2,
        "n_voters": scenario.n_voters,
        "dim_names": scenario.dim_names,
        "electorate": {
            "type": "gaussian_mixture",
            "components": [
                {
                    "weight": cluster.weight,
                    "mean": [cluster.center.x, cluster.center.y],
                    "cov": [
                        [cluster.covariance.xx, cluster.covariance.xy],
                        [cluster.covariance.xy, cluster.covariance.yy],
                    ],
                }
                for cluster in scenario.clusters
            ],
        },
        "candidates": {
            "type": "fixed",
            "positions": [
                {
                    "name": candidate.name,
                    "position": [candidate.position.x, candidate.position.y],
                }
                for candidate in scenario.candidates
            ],
        },
    }


def render_scenario_png_base64(scenario: StudioScenario) -> str:
    config = _to_simulator_config(scenario)
    electorate = electorate_from_config(config, rng=np.random.default_rng(0))
    candidates = candidates_from_config(config)

    fig = plot_electorate(
        electorate=electorate,
        candidates=candidates,
        title=scenario.plot_title or scenario.name,
    )

    buffer = BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    fig.clf()
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("ascii")
