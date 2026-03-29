from __future__ import annotations

import base64

from app.render import _to_simulator_config, render_scenario_png_base64


def test_to_simulator_config_shapes_data_for_visualization(sample_scenario) -> None:
    config = _to_simulator_config(sample_scenario)

    assert config["n_dims"] == 2
    assert config["electorate"]["type"] == "gaussian_mixture"
    assert len(config["electorate"]["components"]) == 2
    assert config["candidates"]["type"] == "fixed"
    assert len(config["candidates"]["positions"]) == 3


def test_render_scenario_png_base64_returns_png_payload(sample_scenario) -> None:
    encoded = render_scenario_png_base64(sample_scenario)
    image_bytes = base64.b64decode(encoded)

    assert image_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(image_bytes) > 1000

