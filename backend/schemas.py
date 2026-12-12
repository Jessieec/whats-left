"""Request and response shapes for the API.
"""

from typing import Literal

from pydantic import BaseModel, Field


class Recipe(BaseModel):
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
