/** Arrays longer than this show only their first items. */
const MAX_ITEMS = 5;

function shorten(value: unknown): unknown {
  if (Array.isArray(value)) {
    const head = value.slice(0, MAX_ITEMS).map(shorten);
    return value.length > MAX_ITEMS ? [...head, `… ${value.length - MAX_ITEMS} more`] : head;
  }
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, shorten(item)]));
  }
  return value;
}

/** Formats a value the library returned as indented JSON, cutting long arrays short. */
export function formatJson(value: unknown): string {
  return value === undefined ? "undefined" : JSON.stringify(shorten(value), null, 2);
}
