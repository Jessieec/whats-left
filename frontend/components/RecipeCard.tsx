import Link from "next/link";
import DifficultyBadge from "@/components/DifficultyBadge";
import type { Recipe } from "@/lib/types";

export default function RecipeCard({ recipe }: { recipe: Recipe }) {
  return (
    <Link
      href={`/recipe/${encodeURIComponent(recipe.id)}`}
      className="block rounded-xl border border-border bg-surface p-5 transition-colors hover:border-accent focus-visible:border-accent focus-visible:outline-none"
    >
      <article>
        <div className="flex items-start justify-between gap-3">
          <h3 className="font-semibold">{recipe.title}</h3>
          <DifficultyBadge difficulty={recipe.difficulty} />
        </div>

        <p className="mt-2 text-sm text-muted">
          {recipe.description}
        </p>

        <p className="mt-3 text-sm text-muted">
          {recipe.minutes} min
        </p>

        <dl className="mt-4 space-y-1 text-sm">
          <div>
            <dt className="inline text-muted">You have: </dt>
            <dd className="inline">{recipe.ingredients_used.join(", ")}</dd>
          </div>
          {recipe.ingredients_missing.length > 0 && (
            <div>
              <dt className="inline text-muted">
                You&apos;ll need:{" "}
              </dt>
              <dd className="inline">{recipe.ingredients_missing.join(", ")}</dd>
            </div>
          )}
        </dl>

        <p className="mt-4 text-sm font-medium text-accent">View recipe →</p>
      </article>
    </Link>
  );
}
