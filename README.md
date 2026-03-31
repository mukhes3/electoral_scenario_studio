# electoral_scenario_studio

`electoral_scenario_studio` is a lightweight companion app for people who want to create and refine 2D political scenarios visually before using them with [electoral_sim](https://github.com/mukhes3/electoral_sim).

It is designed for a simple workflow:

1. describe an electorate in plain language
2. generate a structured scenario with an LLM
3. inspect the scenario as JSON or as a spatial plot
4. refine it conversationally
5. save the result for later use with [electoral_sim](https://github.com/mukhes3/electoral_sim)

This app does not run election simulations itself. It uses the visualization utilities from [electoral_sim](https://github.com/mukhes3/electoral_sim) so you can author scenarios more easily.

## Example screens

The studio is designed around a simple two-part workflow: inspect the structured scenario, then switch back to the spatial preview as you refine it.

### Scenario JSON view

![Scenario JSON view](docs/images/example-scenario-json.png)

### Spatial preview

![Spatial preview](docs/images/example-spatial-preview.png)

## What you need

Before starting, make sure you have:

- Python 3.11 or newer
- Node.js and npm
- an OpenAI API key
- a local copy of [electoral_sim](https://github.com/mukhes3/electoral_sim)

## Installation

Clone this repo:

```bash
git clone https://github.com/mukhes3/electoral_scenario_studio.git
cd electoral_scenario_studio
```

If you do not already have a local checkout of [electoral_sim](https://github.com/mukhes3/electoral_sim), clone that too. The easiest setup assumes the two repos live next to each other:

```text
Offline_projects/
├── electoral_sim/
└── electoral_scenario_studio/
```

Then run the setup script:

```bash
./scripts/setup.sh
```

That script will:

- create `backend/.venv` if needed
- install the backend in editable mode
- install your local [electoral_sim](https://github.com/mukhes3/electoral_sim) checkout in editable mode
- create `backend/.env` from `backend/.env.example` if needed
- install the frontend dependencies

If your local [electoral_sim](https://github.com/mukhes3/electoral_sim) repo is somewhere else, point the script to it like this:

```bash
ELECTORAL_SIM_PATH=/path/to/electoral_sim ./scripts/setup.sh
```

If you already have your OpenAI key in your shell environment, the setup script can also prefill `backend/.env` for you:

```bash
OPENAI_API_KEY=your_api_key_here ./scripts/setup.sh
```

You can use the equivalent `make` target if you prefer:

```bash
make setup
```

## Running the app

After setup, start both backend and frontend together with:

```bash
./scripts/dev.sh
```

Or:

```bash
make dev
```

Then open:

```text
http://localhost:5173
```

If `backend/.env` does not already contain your key, add it there before launching:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
FRONTEND_ORIGIN=http://localhost:5173
```

The older manual workflow still works if you prefer to start backend and frontend separately.

## How to use it

The basic usage flow is:

1. Enter a prompt describing the political setting you want.
2. Click `Generate scenario`.
3. Switch between `Spatial preview` and `Scenario JSON`.
4. Refine the scenario using the same prompt box.
5. Save the JSON when you are happy with it.
6. Use that saved scenario as input for your work with [electoral_sim](https://github.com/mukhes3/electoral_sim).

You can also:

- load an existing JSON scenario
- edit the JSON directly
- re-render the edited scenario
- keep track of the last prompt or refinement in the sidebar



## Running tests

Backend tests:

```bash
cd backend
source .venv/bin/activate
pytest -q
```

Frontend tests:

```bash
cd frontend
npm test
```

## Citation

If you use this package in your research, please cite:

```bibtex
@misc{mukherjee2026electoralsystemssimulatoropen,
      title={Electoral Systems Simulator: An Open Framework for Comparing Electoral Mechanisms Across Voter Distribution Scenarios},
      author={Sumit Mukherjee},
      year={2026},
      eprint={2603.08752},
      archivePrefix={arXiv},
      primaryClass={cs.GT},
      url={https://arxiv.org/abs/2603.08752},
}
```
