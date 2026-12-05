// The analysis itself, without file access, so that it also runs in browsers.
// index.ts loads the bundled rules.tsv and exposes analyze().

export type Position = "prefix" | "suffix" | "none" | "ambiguous";

export interface Result {
  readonly original: string;
  readonly normalized: string;
  readonly corporateType: string | null;
  readonly baseName: string;
  readonly trailing: string | null;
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

function isSpace(char: string): boolean {
  return boundarySpace.test(char);
}

function trimStart(value: string): string {
  let start = 0;
  while (start < value.length && isSpace(value.charAt(start))) start++;
  return value.slice(start);
}

function trimEnd(value: string): string {
  let end = value.length;
  while (end > 0 && isSpace(value.charAt(end - 1))) end--;
  return value.slice(0, end);
}

function trimBoundary(value: string): string {
  return trimEnd(trimStart(value));
}

// In a registered trade name, a space may separate only words written in romaji
// (guidance of the Ministry of Justice).
const romaji = /^[A-Za-z0-9Ａ-Ｚａ-ｚ０-９&'’,\-‐.・＆＇，－．･]$/;

/** Splits what follows a leading entity type at the first space that is not between romaji words. */
function splitTrailing(body: string): [string, string | null] {
  let index = 0;
  while (index < body.length) {
    if (!isSpace(body.charAt(index))) {
      index++;
      continue;
    }
    let end = index;
    while (end < body.length && isSpace(body.charAt(end))) end++;
    if (!(romaji.test(body.charAt(index - 1)) && romaji.test(body.charAt(end)))) {
      return [body.slice(0, index), body.slice(end)];
    }
    index = end;
  }
  return [body, null];
}

/** Entity types inside the name, longest first at each position, without overlaps. */
function findInner(rules: readonly Rule[], name: string): Array<[number, Rule]> {
  const found: Array<[number, Rule]> = [];
  let index = 0;
  while (index < name.length) {
    const rule = rules.find(({ surface }) => name.startsWith(surface, index));
    if (rule) {
      found.push([index, rule]);
      index += rule.surface.length;
    } else {
      index++;
    }
  }
  return found;
}

export function analyzeWith(rules: readonly Rule[], original: string): Result {
  if (typeof original !== "string") {
    throw new TypeError("Company name must be a string");
  }

  const name = trimBoundary(original);
  const prefix = rules.find(({ surface }) => name.startsWith(surface));
  if (prefix?.surface === name) {
    return { original, normalized: prefix.display, corporateType: prefix.corporateType,
      baseName: "", trailing: null, position: "prefix" };
  }

  const suffix = rules.find(({ surface }) => name.endsWith(surface));
  if (prefix && suffix) {
    return { original, normalized: name, corporateType: null, baseName: name, trailing: null,
      position: "ambiguous" };
  }
  if (prefix) {
    const body = trimStart(name.slice(prefix.surface.length));
    const [baseName, trailing] = splitTrailing(body);
    return { original, normalized: prefix.display + body, corporateType: prefix.corporateType,
      baseName, trailing, position: "prefix" };
  }
  if (suffix) {
    const baseName = trimEnd(name.slice(0, -suffix.surface.length));
    return { original, normalized: baseName + suffix.display, corporateType: suffix.corporateType,
      baseName, trailing: null, position: "suffix" };
  }

  const inner = findInner(rules, name);
  const [only] = inner;
  if (only && inner.length === 1) {
    const [index, rule] = only;
    const baseName = trimEnd(name.slice(0, index));
    const rest = name.slice(index + rule.surface.length);
    return { original, normalized: baseName + rule.display + rest, corporateType: rule.corporateType,
      baseName, trailing: trimStart(rest), position: "suffix" };
  }
  return { original, normalized: name, corporateType: null, baseName: name, trailing: null,
    position: inner.length ? "ambiguous" : "none" };
}
