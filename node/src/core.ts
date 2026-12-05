// The analysis itself, without file access, so that it also runs in browsers.
// index.ts loads the bundled rules.tsv and exposes analyze().

export type Position = "prefix" | "suffix" | "none" | "ambiguous";

export interface Result {
  readonly original: string;
  readonly normalized: string;
  readonly corporateType: string | null;
  readonly baseName: string;
  readonly position: Position;
}

export interface Rule {
  readonly surface: string;
  readonly display: string;
  readonly corporateType: string;
}

/** Parses rules.tsv and sorts the rules longest surface first. */
export function parseRules(text: string): Rule[] {
  return text
    .trimEnd()
    .split(/\r?\n/)
    .flatMap((line) => {
      const [surface = "", display = "", corporateType = display] = line.split("\t");
      if (surface.length > 2 && surface.startsWith("（") && surface.endsWith("）")) {
        // Full-width parenthesized forms also match half-width and mixed parentheses.
        const inner = surface.slice(1, -1);
        return ["（", "("].flatMap((opening) => ["）", ")"].map((closing) =>
          ({ surface: opening + inner + closing, display, corporateType })));
      }
      return [{ surface, display, corporateType }];
    })
    .sort((left, right) => right.surface.length - left.surface.length);
}

const boundarySpace = /^[\u0009-\u000D \u3000]$/;

function trimBoundary(value: string): string {
  let start = 0;
  let end = value.length;
  while (start < end && boundarySpace.test(value.charAt(start))) start++;
  while (end > start && boundarySpace.test(value.charAt(end - 1))) end--;
  return value.slice(start, end);
}

export function analyzeWith(rules: readonly Rule[], original: string): Result {
  if (typeof original !== "string") {
    throw new TypeError("Company name must be a string");
  }

  const name = trimBoundary(original);
  const prefix = rules.find(({ surface }) => name.startsWith(surface));
  if (prefix?.surface === name) {
    return { original, normalized: prefix.display, corporateType: prefix.corporateType,
      baseName: "", position: "prefix" };
  }

  const suffix = rules.find(({ surface }) => name.endsWith(surface));
  const match = prefix ?? suffix;
  if (!match || (prefix && suffix)) {
    return { original, normalized: name, corporateType: null, baseName: name,
      position: prefix ? "ambiguous" : "none" };
  }
  const baseName = trimBoundary(prefix
    ? name.slice(match.surface.length)
    : name.slice(0, -match.surface.length));
  return {
    original,
    normalized: prefix ? match.display + baseName : baseName + match.display,
    corporateType: match.corporateType,
    baseName,
    position: prefix ? "prefix" : "suffix",
  };
}
