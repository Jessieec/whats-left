"use client";

import { useState } from "react";
import { MAX_INGREDIENTS } from "@/lib/limits";

type Props = {
  ingredients: string[];
  notice: string | null; // why something couldn't be added, if anything
  onAdd: (values: string[]) => void;
  onRemove: (value: string) => void;
};

export default function IngredientInput({ ingredients, notice, onAdd, onRemove }: Props) {
  const [draft, setDraft] = useState("");
  const isFull = ingredients.length >= MAX_INGREDIENTS;

  function commit() {
    if (!draft.trim()) return;
    onAdd(draft.split(","));
    setDraft("");
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      commit();
    }

    if (e.key === "Backspace" && draft === "" && ingredients.length > 0) {
      onRemove(ingredients[ingredients.length - 1]);
    }
  }

  return (
    <div>
      <label htmlFor="ingredient" className="block text-sm font-medium">
        What&apos;s in your fridge?
      </label>

      <input
        id="ingredient"
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        onKeyDown={handleKeyDown}
        onBlur={commit}
        disabled={isFull}
        aria-describedby="ingredient-help"
        placeholder={isFull ? "Remove an ingredient to add more" : "eggs, rice, soy sauce…"}
        className="mt-2 w-full rounded-lg border border-border bg-surface px-3 py-2 outline-none placeholder:text-muted focus:border-accent disabled:cursor-not-allowed disabled:opacity-60"
      />

      <div id="ingredient-help" className="mt-1.5 flex justify-between gap-4 text-sm">
        <p role="status" className="text-red-700 dark:text-red-300">
          {notice}
        </p>
        {ingredients.length > 0 && (
          <p className="shrink-0 text-muted">
            {ingredients.length} / {MAX_INGREDIENTS}
          </p>
        )}
      </div>

      {ingredients.length > 0 && (
        <ul className="mt-3 flex flex-wrap gap-2">
          {ingredients.map((item) => (
            <li key={item}>
              <button
                type="button"
                onClick={() => onRemove(item)}
                className="rounded-full bg-accent/10 px-3 py-1 text-sm text-accent transition-colors hover:bg-accent/20"
              >
                {item}
                <span aria-hidden="true" className="ml-1.5 opacity-60">×</span>
                <span className="sr-only">Remove {item}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
