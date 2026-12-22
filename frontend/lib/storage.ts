import { useSyncExternalStore } from "react";
import type { Preferences, Recipe } from "@/lib/types";

// Recipes aren't saved on the server yet, so the latest results are kept in
// this browser tab. sessionStorage survives page changes and refreshes, and
// is cleared when the tab closes.
const KEY = "whats-left:results";

export type SavedResults = {
  ingredients: string[];
  recipes: Recipe[];
  preferences?: Preferences;
};

export function saveResults(results: SavedResults) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(results));
  } catch {
    // Storage can be full or blocked
  }
}

let cachedRaw: string | null = null;
let cachedValue: SavedResults | null = null;

function readSnapshot(): SavedResults | null {
  let raw: string | null = null;
  try {
    raw = sessionStorage.getItem(KEY);
  } catch {
    return null;
  }
  if (raw !== cachedRaw) {
    cachedRaw = raw;
    try {
      cachedValue = raw ? (JSON.parse(raw) as SavedResults) : null;
    } catch {
      cachedValue = null;
    }
  }
  return cachedValue;
}

function subscribe() {
  return () => {};
}

/**
 * The saved results:
 * - undefined: not known yet
 * - null: nothing saved in this tab
 */
export function useSavedResults(): SavedResults | null | undefined {
  return useSyncExternalStore(subscribe, readSnapshot, () => undefined);
}
