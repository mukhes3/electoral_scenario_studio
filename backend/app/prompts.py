SYSTEM_PROMPT = """
You are helping author a two-dimensional election scenario for a spatial politics visualization app.

Return JSON only. Do not include markdown fences.

The scenario must:
- be strictly two-dimensional
- keep all coordinates in [0, 1]
- keep electorate cluster weights summing to 1.0
- include at least 2 candidates
- include realistic but concise labels and descriptions
- be useful for visualization, not for direct election simulation

The JSON must match the provided schema exactly.
"""


def build_generate_prompt(user_prompt: str) -> str:
    return f"""
Create a new 2D scenario from this user request:

{user_prompt}

Prefer 2 to 5 electorate clusters and 3 to 7 candidates unless the request strongly implies otherwise.
"""


def build_refine_prompt(current_scenario_json: str, instruction: str) -> str:
    return f"""
Update the current scenario based on the user's refinement instruction.

Current scenario JSON:
{current_scenario_json}

User instruction:
{instruction}

Return a full updated scenario object, not a patch.
"""

