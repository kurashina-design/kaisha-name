// The library's own analysis code with the shared rules, for the browser.
// The site imports this module as "@kurashina-design/kaisha-name". analyze() is the package API; the rest is for the site.
import { analyzeWith, parseRules, type Result } from "#kaisha-core";
import rulesText from "../../../spec/rules.tsv?raw";

export type { Position, Result } from "#kaisha-core";

/** The rules as written in spec/rules.tsv: surface, display and corporate type. */
export const ruleRows = rulesText.trimEnd().split(/\r?\n/).map((line) => {
  const [surface = "", display = "", corporateType = display] = line.split("\t");
  return { surface, display, corporateType };
});

const rules = parseRules(rulesText);

/** How many surface forms are recognized, counting each parenthesis variant. */
export const surfaceCount = rules.length;

export function analyze(original: string): Result {
  return analyzeWith(rules, original);
}
