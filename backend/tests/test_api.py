"""Tests for the API endpoints."""

import pytest

from ai_integration import AIError, mock
from mock_data import MOCK_RECIPES
from schemas import MAX_INGREDIENT_LENGTH, MAX_INGREDIENTS


def generate(client, ingredients):
    """Send a generate request; keeps each test short."""
    return client.post("/recipes/generate", json={"ingredients": ingredients})


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- Generating recipes -------------------------------------------------------


def test_generate_returns_mock_recipes(client):
    response = generate(client, ["rice", "eggs"])

    assert response.status_code == 200
    recipes = response.json()
    assert len(recipes) == len(MOCK_RECIPES)
    assert recipes[0]["title"] == MOCK_RECIPES[0].title


def test_generate_accepts_exactly_the_maximum(client):
    ingredients = [f"item{n}" for n in range(MAX_INGREDIENTS)]

    assert generate(client, ingredients).status_code == 200


def test_ingredients_are_trimmed_before_reaching_the_ai(client, monkeypatch):
    received = []

    def fake_generate(ingredients):
        received.extend(ingredients)
        return MOCK_RECIPES

    monkeypatch.setattr(mock, "generate_recipes", fake_generate)

    generate(client, ["  rice  ", "eggs "])

    assert received == ["rice", "eggs"]

@pytest.mark.parametrize(
    "ingredients",
    [
        [],                                        # nothing to cook with
        [f"item{n}" for n in range(MAX_INGREDIENTS + 1)],  # too many
        ["x" * (MAX_INGREDIENT_LENGTH + 1)],       # one ingredient too long
        ["   "],                                   # only spaces
    ],
    ids=["empty-list", "too-many", "too-long", "blank"],
)
def test_invalid_ingredients_are_rejected(client, monkeypatch, ingredients):
    def must_not_be_called(_):
        raise AssertionError("the AI should not be called for invalid input")

    monkeypatch.setattr(mock, "generate_recipes", must_not_be_called)

    assert generate(client, ingredients).status_code == 422

def test_unknown_provider_returns_502(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "banana")

    response = generate(client, ["rice"])

    assert response.status_code == 502
    assert response.json() == {"detail": "Recipe generation failed. Try again."}


def test_provider_error_returns_502_without_leaking_details(client, monkeypatch):
    def failing_generate(_):
        raise AIError("secret internal reason")

    monkeypatch.setattr(mock, "generate_recipes", failing_generate)

    response = generate(client, ["rice"])

    assert response.status_code == 502
    assert "secret internal reason" not in response.text
