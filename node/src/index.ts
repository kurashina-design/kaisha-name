import { readFileSync } from "node:fs";
import { analyzeWith, parseRules, type Result } from "./core.js";

export type { Position, Result } from "./core.js";

const rules = parseRules(readFileSync(new URL("./rules.tsv", import.meta.url), "utf8"));

export function analyze(original: string): Result {
  return analyzeWith(rules, original);
}
