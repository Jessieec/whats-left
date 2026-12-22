"""Mock provider: returns hardcoded recipes, filtered by the chosen difficulty."""

from mock_data import MOCK_RECIPES
from schemas import Preferences, Recipe


def generate_recipes(ingredients: list[str], preferences: Preferences) -> list[Recipe]:
    if preferences.difficulty == "mixed":
        return [
            next(r for r in MOCK_RECIPES if r.difficulty == level)
            for level in ("easy", "medium", "hard")
        ]
    return [r for r in MOCK_RECIPES if r.difficulty == preferences.difficulty]
