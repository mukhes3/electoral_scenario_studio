import { ChangeEvent, FormEvent, useEffect, useRef, useState } from "react";

import { StudioScenario } from "./types";

const API_BASE = "http://localhost:8000";

const starterPrompt =
  "Create a 2D electorate with urban progressives, suburban moderates, and rural conservatives. Add a centrist candidate and two more ideologically distinct candidates.";

async function postJson<T>(path: string, payload: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Request failed");
  }

  return response.json() as Promise<T>;
}

function slugify(value: string): string {
  return value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || "scenario";
}

export default function App() {
  const [message, setMessage] = useState(starterPrompt);
  const [scenario, setScenario] = useState<StudioScenario | null>(null);
  const [scenarioJson, setScenarioJson] = useState("");
  const [imageBase64, setImageBase64] = useState<string | null>(null);
  const [status, setStatus] = useState("Describe a scenario to get started.");
  const [isBusy, setIsBusy] = useState(false);
  const [activePanel, setActivePanel] = useState<"preview" | "json">("preview");
  const [lastPrompt, setLastPrompt] = useState("");
  const [lastPromptLabel, setLastPromptLabel] = useState("Last prompt");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (scenario) {
      setScenarioJson(JSON.stringify(scenario, null, 2));
    }
  }, [scenario]);

  async function refreshRender(nextScenario: StudioScenario) {
    const data = await postJson<{ image_base64: string }>("/api/render", {
      scenario: nextScenario,
    });
    setImageBase64(data.image_base64);
  }

  async function handleSubmitMessage(event: FormEvent) {
    event.preventDefault();
    setIsBusy(true);
    try {
      if (!scenario) {
        setStatus("Generating a new scenario...");
        setLastPrompt(message);
        setLastPromptLabel("Initial prompt");
        const data = await postJson<{ scenario: StudioScenario; rationale: string }>(
          "/api/scenarios/generate",
          { prompt: message },
        );
        setScenario(data.scenario);
        await refreshRender(data.scenario);
        setStatus(data.rationale);
        return;
      }

      setStatus("Applying refinement...");
      setLastPrompt(message);
      setLastPromptLabel("Last refinement");
      const data = await postJson<{ scenario: StudioScenario; rationale: string }>(
        "/api/scenarios/refine",
        { scenario, instruction: message },
      );
      setScenario(data.scenario);
      await refreshRender(data.scenario);
      setMessage("");
      setStatus(data.rationale);
    } catch (error) {
      setStatus(
        error instanceof Error
          ? error.message
          : scenario
            ? "Scenario refinement failed."
            : "Scenario generation failed.",
      );
    } finally {
      setIsBusy(false);
    }
  }

  async function handleRenderFromEditor() {
    setIsBusy(true);
    setStatus("Rendering edited scenario...");
    try {
      const parsed = JSON.parse(scenarioJson) as StudioScenario;
      setScenario(parsed);
      await refreshRender(parsed);
      setStatus("Rendered the edited scenario successfully.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Scenario rendering failed.");
    } finally {
      setIsBusy(false);
    }
  }

  function handleDownloadJson() {
    if (!scenarioJson) {
      setStatus("There is no scenario JSON to save yet.");
      return;
    }

    try {
      const parsed = JSON.parse(scenarioJson) as Partial<StudioScenario>;
      const filename = `${slugify(parsed.name ?? "scenario")}.json`;
      const blob = new Blob([JSON.stringify(parsed, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = filename;
      anchor.click();
      URL.revokeObjectURL(url);
      setStatus(`Saved ${filename}.`);
    } catch (error) {
      setStatus(
        error instanceof Error
          ? `Cannot save invalid JSON: ${error.message}`
          : "Cannot save invalid JSON.",
      );
    }
  }

  function handleChooseJsonFile() {
    fileInputRef.current?.click();
  }

  async function handleLoadJson(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) {
      return;
    }

    setIsBusy(true);
    setStatus(`Loading ${file.name}...`);

    try {
      const text = await file.text();
      const parsed = JSON.parse(text) as StudioScenario;
      setScenario(parsed);
      setScenarioJson(JSON.stringify(parsed, null, 2));
      await refreshRender(parsed);
      setStatus(`Loaded ${file.name}.`);
    } catch (error) {
      setStatus(
        error instanceof Error
          ? `Could not load JSON: ${error.message}`
          : "Could not load JSON.",
      );
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <div className="app-shell">
      <aside className="left-panel">
        <div className="hero-card">
          <p className="eyebrow">electoral scenario studio</p>
          <h1>Author political space in conversation.</h1>
          <p className="lede">
            Generate a 2D electorate, inspect the structured scenario, and refine it
            iteratively before exporting it into the broader simulation workflow.
          </p>
        </div>

        <form className="card" onSubmit={handleSubmitMessage}>
          <label className="label" htmlFor="message">
            {scenario ? "Continue refining the current scenario" : "Describe scenrio"}
          </label>
          <textarea
            id="message"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            rows={7}
            placeholder={
              scenario
                ? "Make the suburban bloc larger and move the centrist candidate slightly left."
                : "Create a 2D electorate with urban progressives, suburban moderates, and rural conservatives."
            }
          />
          <button disabled={isBusy} type="submit">
            {scenario ? "Send refinement" : "Generate scenario"}
          </button>
        </form>

        <div className="status-card">
          <span className="status-label">Status</span>
          <p className="status-message">{status}</p>
        </div>

        <div className="prompt-card">
          <span className="status-label">{lastPromptLabel}</span>
          <p className="prompt-message">
            {lastPrompt || "The most recent generate/refine instruction will appear here."}
          </p>
        </div>
      </aside>

      <main className="main-panel">
        <section className="workspace-card">
          <div className="section-header">
            <div>
              <h2>{activePanel === "preview" ? "Spatial preview" : "Scenario JSON"}</h2>
              <span>{scenario?.name ?? "No scenario yet"}</span>
            </div>
            <div className="panel-toggle" role="tablist" aria-label="Workspace panel">
              <button
                aria-selected={activePanel === "preview"}
                className={activePanel === "preview" ? "toggle-active" : "toggle-button"}
                onClick={() => setActivePanel("preview")}
                type="button"
              >
                Spatial preview
              </button>
              <button
                aria-selected={activePanel === "json"}
                className={activePanel === "json" ? "toggle-active" : "toggle-button"}
                onClick={() => setActivePanel("json")}
                type="button"
              >
                Scenario JSON
              </button>
            </div>
          </div>

          {activePanel === "preview" ? (
            <div className="preview-stage">
              {imageBase64 ? (
                <img
                  alt="Scenario preview"
                  className="preview-image"
                  src={`data:image/png;base64,${imageBase64}`}
                />
              ) : (
                <div className="empty-state">
                  Generate a scenario to render the electorate and candidate layout.
                </div>
              )}
            </div>
          ) : (
            <div className="editor-stage">
              <div className="section-actions">
                <input
                  ref={fileInputRef}
                  accept=".json,application/json"
                  className="hidden-file-input"
                  onChange={handleLoadJson}
                  type="file"
                />
                <button disabled={isBusy} onClick={handleChooseJsonFile} type="button">
                  Load JSON
                </button>
                <button disabled={isBusy || !scenarioJson} onClick={handleDownloadJson} type="button">
                  Save JSON
                </button>
                <button
                  disabled={isBusy || !scenarioJson}
                  onClick={handleRenderFromEditor}
                  type="button"
                >
                  Render edited JSON
                </button>
              </div>
              <textarea
                className="json-editor"
                value={scenarioJson}
                onChange={(event) => setScenarioJson(event.target.value)}
                placeholder="Scenario JSON will appear here after generation."
              />
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
