"""FastAPI application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from mock_data import MOCK_RECIPES
from schemas import GenerateRequest, Recipe

app = FastAPI(title="What's Left API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/recipes/generate", response_model=list[Recipe])
def generate_recipes(request: GenerateRequest) -> list[Recipe]:
    """Return recipe suggestions for the given ingredients.
    """
    return MOCK_RECIPES
