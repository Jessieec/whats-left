import type { Recipe } from "@/lib/types";

const DIFFICULTY_STYLES: Record<Recipe["difficulty"], string> = {
  easy: "bg-green-100 text-green-800",
  medium: "bg-amber-100 text-amber-800",
  hard: "bg-red-100 text-red-800",
};

export default function DifficultyBadge({ difficulty }: { difficulty: Recipe["difficulty"] }) {
  return (
    <span className={`shrink-0 rounded-full px-2 py-0.5 text-xs ${DIFFICULTY_STYLES[difficulty]}`}>
      {difficulty}
    </span>
  );
}
