#Request and response shapes for the API.

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class Recipe(BaseModel):
    # Reject unknown fields, making JSON schema strict for the AI
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    minutes: int
    difficulty: Literal["easy", "medium", "hard"]
    ingredients_used: list[str]
    ingredients_missing: list[str]
    steps: list[str]


MAX_INGREDIENTS = 20
MAX_INGREDIENT_LENGTH = 50

Ingredient = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_INGREDIENT_LENGTH)
]


# "mixed" = one easy, one medium and one hard recipe
DifficultyChoice = Literal["mixed", "easy", "medium", "hard"]


class Preferences(BaseModel):
    """Optional cooking preferences. More (time, equipment...) will be added here."""

    # Reject unknown preference names, so a typo is an error instead of being ignored
    model_config = ConfigDict(extra="forbid")

    difficulty: DifficultyChoice = "mixed"


class GenerateRequest(BaseModel):
    # Limits keep prompts small before any AI call happens
    ingredients: list[Ingredient] = Field(min_length=1, max_length=MAX_INGREDIENTS)
    preferences: Preferences = Field(default_factory=Preferences)


class RecipeList(BaseModel):
    """What the AI returns. Wrapped in an object because AI structured
    output needs the top level to be an object."""

    model_config = ConfigDict(extra="forbid")

    recipes: list[Recipe]
