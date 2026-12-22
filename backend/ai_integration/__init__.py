"""Recipe generation, with a switchable AI provider.

Set AI_PROVIDER in backend to choose where recipes come from:
    mock   - hardcoded recipes
    codex  - Codex CLI signed in with a ChatGPT account
    openai - OpenAI API (needs OPENAI_API_KEY)

Every provider has the same function: generate_recipes(ingredients, preferences) -> list[Recipe].
The rest of the app only calls the generate_recipes below and never needs to
know which provider is active.
"""

import os

from dotenv import load_dotenv

from schemas import Preferences, Recipe

load_dotenv()  # reads backend/.env into environment variables


class AIError(Exception):
    """Raised when a provider can't produce recipes (not set up, failed, bad output)."""


def generate_recipes(ingredients: list[str], preferences: Preferences) -> list[Recipe]:
    provider = os.getenv("AI_PROVIDER", "mock").strip().lower()

    # Providers are imported only when used, e.g. the mock works even if Codex isn't installed.
    if provider == "mock":
        from ai_integration import mock
        return mock.generate_recipes(ingredients, preferences)

    if provider == "codex":
        from ai_integration import codex_cli
        return codex_cli.generate_recipes(ingredients, preferences)

    if provider == "openai":
        from ai_integration import openai_api
        return openai_api.generate_recipes(ingredients, preferences)

    raise AIError(f"Unknown AI_PROVIDER '{provider}'. Use mock, codex or openai.")
