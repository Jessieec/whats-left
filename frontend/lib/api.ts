import type { Recipe } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function generateRecipes(ingredients: string[]): Promise<Recipe[]> {
  if (ingredients.length === 0) {
    throw new Error("Add at least one ingredient first.");
  }

  //only throws when the server can't be reached at all
  let response: Response;
  try {
    response = await fetch(`${API_URL}/recipes/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ingredients }),
    });
  } catch {
    throw new Error("Can't reach the server. Is the backend running?");
  }

  if (!response.ok) {
    throw new Error(`Something went wrong (error ${response.status}).`);
  }

  return response.json();
}
