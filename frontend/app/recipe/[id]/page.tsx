"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import DifficultyBadge from "@/components/DifficultyBadge";
import { useSavedResults } from "@/lib/storage";

function decodeId(raw: string) {
  try {
    return decodeURIComponent(raw);
  } catch {
    return raw;
  }
}

export default function RecipePage() {
  const { id } = useParams<{ id: string }>();
  const saved = useSavedResults();
  const recipe =
    saved === undefined
      ? undefined
      : (saved?.recipes.find((r) => r.id === decodeId(id)) ?? null);

  return (
    <main className="mx-auto w-full max-w-3xl p-8">
      <Link href="/" className="text-sm font-medium text-accent hover:text-accent-hover">
        ← Back to results
      </Link>

      {recipe === null && (
        <div className="mt-6 rounded-xl border border-border bg-surface p-6">
          <h1 className="text-xl font-semibold">Recipe not found</h1>
          <p className="mt-2 text-muted">
            Recipes are only kept while this tab is open. Go back and generate new ones.
          </p>
        </div>
      )}

      {recipe && (
        <article className="mt-6 rounded-xl border border-border bg-surface p-6">
          <div className="flex items-start justify-between gap-3">
            <h1 className="text-2xl font-semibold">{recipe.title}</h1>
            <DifficultyBadge difficulty={recipe.difficulty} />
          </div>
          <p className="mt-2 text-muted">{recipe.description}</p>
          <p className="mt-2 text-sm text-muted">{recipe.minutes} min</p>

          <section className="mt-6 grid gap-6 sm:grid-cols-2">
            <div>
              <h2 className="font-semibold">You have</h2>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
                {recipe.ingredients_used.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>

            {recipe.ingredients_missing.length > 0 && (
              <div>
                <h2 className="font-semibold">You&apos;ll also need</h2>
                <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
                  {recipe.ingredients_missing.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            )}
          </section>

          <section className="mt-8">
            <h2 className="font-semibold">Steps</h2>
            <ol className="mt-3 space-y-3">
              {recipe.steps.map((step, index) => (
                <li key={index} className="flex gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-accent text-xs font-medium text-accent-foreground">
                    {index + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          </section>
        </article>
      )}
    </main>
  );
}
