---
title: "Entity types and spellings"
description: "Every entity type the library recognizes and the spellings that map to it."
demo: corporate-types
category: reference
order: 1
uses: [rules.tsv, corporateType]
---

## How it works

The table comes from `spec/rules.tsv`, the one rule file that the Node.js, Python and Java packages all bundle.

- A form in full-width parentheses, such as `（株）`, also matches `(株)`, `（株)` and `(株）`. The table shows only the full-width form.
- When several spellings match at the same end, the longest wins: `医療法人社団` before `医療法人`.
- Some abbreviations cannot tell the exact type. `（医）` becomes `医療法人`, and `（社）` and `㈳` become `社団法人`, without guessing 社団 / 財団 or 一般 / 公益.

To add a spelling, see [Contributing](/docs/contributing).
