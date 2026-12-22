# What's Left

## Overview

**What's Left** is an AI-powered cooking platform designed for students and people living independently who often have limited ingredients, kitchen tools, time, and energy to decide what to cook.

The platform helps users turn ingredients they already have into realistic meal ideas. Users can enter available ingredients and cooking preferences, receive meal recommendations from the cooking assistant, select a recipe, and interact with the assistant for step by step instructions and other cooking questions.

Apart from recipe generation, What's Left is designed as a lightweight cooking community where users can save recipes, keep a personal cooking history, share photos of meals they have made, and interact with other users' cooking posts.

The core experience follows a simple flow:

**Ingredients → Meal Discovery → AI Cooking Assistant → Cook → Save & Share**

## Target Users

What's Left is primarily designed for:

* University students living alone or with roommates
* Young adults cooking primarily for themselves
* People with busy schedules and limited time to cook
* Users with limited budgets or kitchen equipment
* People who frequently have leftover or miscellaneous ingredients
* Beginner or casual cooks who struggle to decide what to make
* Users who want to cook more often instead of ordering takeout
* People interested in reducing food waste by using ingredients they already have

## Core Features

### AI Cooking Assistant

Users can enter ingredients currently available in their fridge and receive meal recommendations based on what they already have.

Optional preferences and constraints can include:

* Cooking time
* Energy/effort level
* Available kitchen equipment
* Dietary preferences
* Budget
* Cleanup preference

After selecting a meal, users can continue interacting with the assitant to ask about cooking techniques, ingredient alternatives, or modifications.

### Recipe Management

Users can save AI-generated recipes they want to make again and maintain a history of meals they have cooked.

### Cooking Journal & Sharing

After cooking a meal, users can upload a photo and create a cooking post. These posts form both a personal cooking journal and a lightweight community feed where users can discover what others have made.

### Social Interaction

Users can interact with cooking posts through lightweight social features such as:

* Likes
* Saved posts
* Shared cooking experiences

The social layer is intentionally focused on cooking rather than building a full social networking platform.

## Planned User Flow

1. Enter available fridge or pantry ingredients.
2. Optionally select cooking preferences or constraints.
3. Receive AI-generated meal recommendations.
4. Select a meal and view its recipe.
5. Ask the AI assistant follow-up cooking questions.
6. Cook the meal.
7. Save the recipe and record it in cooking history.
8. Upload a photo and share what was made.
9. Discover and interact with meals shared by other users.

## Tech Stack

### Frontend

* Next.js
* React
* TypeScript

### Backend

* Python
* FastAPI
* REST APIs

### Database

* PostgreSQL

### AI Integration

Recipe generation uses a switchable provider, chosen with `AI_PROVIDER` in `backend/.env`:

* `mock`: hardcoded recipes (for UI work)
* `codex`: Codex CLI signed in with a ChatGPT account
* `openai`: OpenAI API

### Planned Infrastructure

* User authentication
* Object storage for user-uploaded images
* Docker for local development and deployment

## System Architecture

The application follows a client-server architecture with the frontend communicating with a Python backend through REST APIs.

The FastAPI backend serves as the main application layer, handling business logic, user data, recipes, posts, likes, and communication with external services such as the OpenAI API.

## Running Locally

The app has two parts that run at the same time, each in its own terminal: the **backend** (FastAPI) and the **frontend** (Next.js).

### Requirements

* Python 3.11+
* Node.js 20+
* Optional, for real AI recipes: the Codex CLI signed in with ChatGPT, or an OpenAI API key

### 1. Backend (http://localhost:8000)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Check that it's running at http://localhost:8000/health. To try the API directly, use the interactive docs at http://localhost:8000/docs.

### 2. Frontend (http://localhost:3000)

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000. Use `localhost`, not `127.0.0.1`: the backend only accepts requests from `http://localhost:3000`.

### Choosing an AI provider

`backend/.env` starts with `AI_PROVIDER=mock`, which works without any AI setup. To get real recipes, change it and restart the backend:

| Provider | Settings in `backend/.env` |
|---|---|
| `mock` | None |
| `codex` | `CODEX_PATH`: path to the `codex` program, or leave empty if `codex` is on your PATH. With the ChatGPT desktop app it's `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`. Optional: `CODEX_MODEL` |
| `openai` | `OPENAI_API_KEY`. Optional: `OPENAI_MODEL` (default `gpt-4o-mini`) |

Real AI takes a few seconds per request with `openai` and about 10 to 20 seconds with `codex`. If generation fails, the page shows an error and the backend terminal logs the reason.

### Running tests
```bash
cd backend
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```
