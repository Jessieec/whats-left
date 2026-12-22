#FastAPI application entry point.

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import ai_integration
from schemas import GenerateRequest, Recipe

logger = logging.getLogger(__name__)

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
    #Return recipe suggestions for the given ingredients.
    try:
        return ai_integration.generate_recipes(request.ingredients, request.preferences)
    except ai_integration.AIError as e:
        logger.error("Recipe generation failed: %s", e)
        raise HTTPException(status_code=502, detail="Recipe generation failed. Try again.")
