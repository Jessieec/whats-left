"""OpenAI API provider: needs OPENAI_API_KEY in .env."""

import os

import openai
from pydantic import ValidationError

from ai_integration import AIError
from prompts.recipes import RECIPE_SYSTEM_PROMPT, recipe_user_prompt
from schemas import Preferences, Recipe, RecipeList

MAX_OUTPUT_TOKENS = 2000  # caps the length of one answer
TIMEOUT_SECONDS = 60


def generate_recipes(ingredients: list[str], preferences: Preferences) -> list[Recipe]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "").strip() or "gpt-4o-mini"
    if not api_key:
        raise AIError("OPENAI_API_KEY is not set in .env.")

    client = openai.OpenAI(api_key=api_key, timeout=TIMEOUT_SECONDS)

    try:
        response = client.responses.parse(
            model=model,
            instructions=RECIPE_SYSTEM_PROMPT,
            input=recipe_user_prompt(ingredients, preferences),
            text_format=RecipeList,  # structured output: the answer must match RecipeList
            max_output_tokens=MAX_OUTPUT_TOKENS,
        )
    except openai.OpenAIError as e:
        # Wrong key, no credit, rate limit, network problem, cut-off answer...
        raise AIError(f"OpenAI request failed: {type(e).__name__}: {e}")
    except ValidationError as e:
        raise AIError(f"OpenAI answer didn't match the Recipe schema: {e}")

    if response.output_parsed is None:
        raise AIError("OpenAI returned no recipes (the model may have refused).")

    return response.output_parsed.recipes
