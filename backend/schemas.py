#Request and response shapes for the API.

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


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


class GenerateRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1)


class RecipeList(BaseModel):
    """What the AI returns. Wrapped in an object because AI structured
    output needs the top level to be an object."""

    model_config = ConfigDict(extra="forbid")

    recipes: list[Recipe]
