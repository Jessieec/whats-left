export interface Recipe {
  id: string;
  title: string;
  description: string;
  minutes: number;
  difficulty: "easy" | "medium" | "hard";
  ingredients_used: string[];    // from what the user typed as available ingredients
  ingredients_missing: string[]; // the "you'll also need" list of ingredients
  steps: string[];
}

// "mixed" = one easy, one medium and one hard recipe
export type DifficultyChoice = "mixed" | Recipe["difficulty"];

// Optional cooking preferences sent with each request (more will be added later)
export interface Preferences {
  difficulty: DifficultyChoice;
}

export const DEFAULT_PREFERENCES: Preferences = { difficulty: "mixed" };
