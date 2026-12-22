import type { DifficultyChoice } from "@/lib/types";

const OPTIONS: { value: DifficultyChoice; label: string }[] = [
  { value: "mixed", label: "Mixed" },
  { value: "easy", label: "Easy" },
  { value: "medium", label: "Medium" },
  { value: "hard", label: "Hard" },
];

type Props = {
  value: DifficultyChoice;
  onChange: (value: DifficultyChoice) => void;
  disabled?: boolean;
};

export default function DifficultyPicker({ value, onChange, disabled }: Props) {
  return (
    <fieldset className="mt-5" disabled={disabled}>
      <legend className="text-sm font-medium">Difficulty</legend>

      <div className="mt-2 flex flex-wrap gap-2">
        {OPTIONS.map((option) => (
          <label key={option.value} className="cursor-pointer">
            <input
              type="radio"
              name="difficulty"
              value={option.value}
              checked={value === option.value}
              onChange={() => onChange(option.value)}
              className="peer sr-only"
            />
            <span className="block rounded-full border border-border bg-surface px-4 py-1.5 text-sm transition-colors hover:border-accent peer-checked:border-accent peer-checked:bg-accent peer-checked:text-accent-foreground peer-focus-visible:ring-2 peer-focus-visible:ring-accent peer-focus-visible:ring-offset-2 peer-disabled:cursor-not-allowed peer-disabled:opacity-60">
              {option.label}
            </span>
          </label>
        ))}
      </div>

      <p className="mt-1.5 text-sm text-muted">
        {value === "mixed" ? "One easy, one medium and one hard recipe." : `All ${value} recipes.`}
      </p>
    </fieldset>
  );
}
