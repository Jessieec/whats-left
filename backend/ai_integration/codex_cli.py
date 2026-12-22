"""Codex CLI provider: runs `codex exec` using your ChatGPT sign-in.

Locked down so the AI can only answer the prompt:
- read-only sandbox, run in an empty temporary folder
- ignores your personal Codex config and rules (no plugins or MCP servers)
- OPENAI_API_KEY is removed from its environment, so it always uses the ChatGPT login
- the prompt goes in through stdin, never through a shell
"""

import json
import os
import subprocess
import tempfile
from pathlib import Path

from pydantic import ValidationError

from ai_integration import AIError
from prompts.recipes import RECIPE_SYSTEM_PROMPT, recipe_user_prompt
from schemas import Preferences, Recipe, RecipeList

TIMEOUT_SECONDS = 180


def generate_recipes(ingredients: list[str], preferences: Preferences) -> list[Recipe]:
    codex = os.getenv("CODEX_PATH", "").strip() or "codex"
    model = os.getenv("CODEX_MODEL", "").strip()
    prompt = RECIPE_SYSTEM_PROMPT + "\n" + recipe_user_prompt(ingredients, preferences)

    with tempfile.TemporaryDirectory() as workdir:
        schema_file = Path(workdir) / "schema.json"
        answer_file = Path(workdir) / "answer.json"
        schema_file.write_text(json.dumps(RecipeList.model_json_schema()))

        command = [
            codex, "exec",
            "--sandbox", "read-only",
            "--cd", workdir,
            "--skip-git-repo-check",
            "--ephemeral",
            "--ignore-user-config",
            "--ignore-rules",
            "--output-schema", str(schema_file),
            "--output-last-message", str(answer_file),
        ]
        if model:
            command += ["--model", model]
        command.append("-")

        env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}

        try:
            result = subprocess.run(
                command,
                input=prompt,
                cwd=workdir,
                env=env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
            )
        except FileNotFoundError:
            raise AIError(f"Codex CLI not found at '{codex}'. Set CODEX_PATH in .env.")
        except subprocess.TimeoutExpired:
            raise AIError(f"Codex took longer than {TIMEOUT_SECONDS} seconds.")

        if result.returncode != 0:
            details = (result.stderr or result.stdout).strip()[-500:]
            raise AIError(f"Codex exited with code {result.returncode}: {details}")

        if not answer_file.exists() or not answer_file.read_text().strip():
            raise AIError("Codex finished but wrote no answer.")

        try:
            return RecipeList.model_validate_json(answer_file.read_text()).recipes
        except ValidationError as e:
            raise AIError(f"Codex answer didn't match the Recipe schema: {e}")
