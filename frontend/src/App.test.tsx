import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";

const sampleScenario = {
  name: "Imported Scenario",
  description: "Scenario used in frontend tests.",
  dim_names: ["economic (left-right)", "social (libertarian-authoritarian)"],
  n_voters: 1200,
  clusters: [
    {
      label: "Center-left",
      weight: 0.55,
      center: { x: 0.4, y: 0.45 },
      covariance: { xx: 0.02, xy: 0.005, yy: 0.02 },
      color: "#5B8DEF",
    },
    {
      label: "Center-right",
      weight: 0.45,
      center: { x: 0.66, y: 0.56 },
      covariance: { xx: 0.025, xy: -0.004, yy: 0.018 },
      color: "#E9A03B",
    },
  ],
  candidates: [
    {
      name: "Progressive",
      position: { x: 0.32, y: 0.4 },
      color: "#3A86FF",
    },
    {
      name: "Centrist",
      position: { x: 0.5, y: 0.5 },
      color: "#2A9D8F",
    },
    {
      name: "Conservative",
      position: { x: 0.76, y: 0.62 },
      color: "#E76F51",
    },
  ],
  plot_title: "Imported Scenario",
  bounds_note: null,
  version: "v1" as const,
};

describe("App", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    fetchMock.mockReset();
  });

  it("uses one composer to generate first and refine afterward", async () => {
    fetchMock
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          scenario: sampleScenario,
          rationale: "Generated scenario.",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ image_base64: "ZmFrZQ==" }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          scenario: { ...sampleScenario, name: "Refined Scenario" },
          rationale: "Refined scenario.",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ image_base64: "cmVmaW5lZA==" }),
      });

    const user = userEvent.setup();
    render(<App />);

    await user.clear(screen.getByLabelText("Describe scenrio"));
    await user.type(screen.getByLabelText("Describe scenrio"), "Create a test scenario.");
    await user.click(screen.getByRole("button", { name: "Generate scenario" }));

    await waitFor(() => {
      expect(screen.getByLabelText("Continue refining the current scenario")).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Send refinement" })).toBeInTheDocument();
      expect(screen.getByText("Imported Scenario")).toBeInTheDocument();
      expect(screen.getByText("Generated scenario.")).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: "Scenario JSON" }));
    expect(
      screen.getByPlaceholderText("Scenario JSON will appear here after generation."),
    ).toBeInTheDocument();

    await user.clear(screen.getByLabelText("Continue refining the current scenario"));
    await user.type(
      screen.getByLabelText("Continue refining the current scenario"),
      "Make the center-left bloc larger.",
    );
    await user.click(screen.getByRole("button", { name: "Send refinement" }));

    await waitFor(() => {
      expect(screen.getByText("Refined Scenario")).toBeInTheDocument();
      expect(screen.getByText("Refined scenario.")).toBeInTheDocument();
    });

    expect(fetchMock).toHaveBeenCalledTimes(4);
    expect(fetchMock.mock.calls[0][0]).toContain("/api/scenarios/generate");
    expect(fetchMock.mock.calls[2][0]).toContain("/api/scenarios/refine");
  });

  it("loads a saved JSON scenario and renders it", async () => {
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({ image_base64: "ZmFrZQ==" }),
    });

    const user = userEvent.setup();
    const { container } = render(<App />);

    await user.click(screen.getByRole("button", { name: "Scenario JSON" }));

    const fileInput = container.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File([JSON.stringify(sampleScenario)], "imported_scenario.json", {
      type: "application/json",
    });
    Object.defineProperty(file, "text", {
      value: async () => JSON.stringify(sampleScenario),
    });

    await user.upload(fileInput, file);

    await waitFor(() => {
      expect(
        screen.getByPlaceholderText("Scenario JSON will appear here after generation."),
      ).toHaveValue(JSON.stringify(sampleScenario, null, 2));
      expect(screen.getByText("Loaded imported_scenario.json.")).toBeInTheDocument();
      expect(screen.getByText("Imported Scenario")).toBeInTheDocument();
    });

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toContain("/api/render");
  });
});
