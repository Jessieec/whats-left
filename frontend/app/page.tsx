"use client";

import { useState } from "react";
import DifficultyPicker from "@/components/DifficultyPicker";
import IngredientInput from "@/components/IngredientInput";
import RecipeCard from "@/components/RecipeCard";
import { generateRecipes } from "@/lib/api";
import { MAX_INGREDIENT_LENGTH, MAX_INGREDIENTS } from "@/lib/limits";
import { saveResults, useSavedResults, type SavedResults } from "@/lib/storage";
import { DEFAULT_PREFERENCES, type Preferences, type Recipe } from "@/lib/types";

export default function Home() {
  const saved = useSavedResults();

  return (
    <HomeContent
      key={saved === undefined ? "loading" : "ready"}
      initial={saved ?? null}
    />
  );
}

function HomeContent({ initial }: { initial: SavedResults | null }) {
  const [ingredients, setIngredients] = useState<string[]>(initial?.ingredients ?? []);
  const [recipes, setRecipes] = useState<Recipe[]>(initial?.recipes ?? []);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasGenerated, setHasGenerated] = useState(initial !== null);
  const [notice, setNotice] = useState<string | null>(null);
  const [preferences, setPreferences] = useState<Preferences>(
    initial?.preferences ?? DEFAULT_PREFERENCES,
  );


  function addIngredients(parts: string[]) {
    const next = [...ingredients];
    let problem: string | null = null;

    for (const part of parts) {
      const name = part.trim().toLowerCase();
      if (!name || next.includes(name)) continue;

      if (name.length > MAX_INGREDIENT_LENGTH) {
        problem = `Keep each ingredient to ${MAX_INGREDIENT_LENGTH} characters or fewer.`;
        continue;
      }
      if (next.length >= MAX_INGREDIENTS) {
        problem = `You can add up to ${MAX_INGREDIENTS} ingredients.`;
        break;
      }
      next.push(name);
    }

    setIngredients(next);
    setNotice(problem);
  }

  function removeIngredient(name: string) {
    setIngredients((prev) => prev.filter((i) => i !== name));
    setNotice(null);
  }

  async function handleGenerate() {
    setIsLoading(true);
    setError(null);

    try {
      const results = await generateRecipes(ingredients, preferences);
      setRecipes(results);
      setHasGenerated(true);
      saveResults({ ingredients, recipes: results, preferences });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setRecipes([]);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-3xl font-semibold">What&apos;s Left</h1>
      <p className="mt-1 text-muted">
        Tell me what you have and I&apos;ll tell you what to make.
      </p>

      <div className="mt-8">
        <IngredientInput
          ingredients={ingredients}
          notice={notice}
          onAdd={addIngredients}
          onRemove={removeIngredient}
        />

        <DifficultyPicker
          value={preferences.difficulty}
          onChange={(difficulty) => setPreferences({ ...preferences, difficulty })}
          disabled={isLoading}
        />

        <button
          type="button"
          onClick={handleGenerate}
          disabled={ingredients.length === 0 || isLoading}
          className="mt-4 rounded-lg bg-accent px-5 py-2.5 font-medium text-accent-foreground transition-colors hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-40"
        >
          {isLoading ? "Finding recipes…" : "Generate"}
        </button>
      </div>

      <section className="mt-10">
        {isLoading && (
          <p className="text-muted">Looking through your ingredients…</p>
        )}

        {!isLoading && error && (
          <p className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </p>
        )}

        {!isLoading && !error && recipes.length > 0 && (
          <div className="grid gap-4 sm:grid-cols-2">
            {recipes.map((recipe) => (
              <RecipeCard key={recipe.id} recipe={recipe} />
            ))}
          </div>
        )}

        {!isLoading && !error && hasGenerated && recipes.length === 0 && (
          <p className="text-muted">
            No matches yet. Try adding another ingredient.
          </p>
        )}
      </section>
    </main>
  );
}
