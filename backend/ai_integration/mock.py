"""Mock provider: returns hardcoded recipes."""

from mock_data import MOCK_RECIPES
from schemas import Recipe


def generate_recipes(ingredients: list[str]) -> list[Recipe]:
    return MOCK_RECIPES
