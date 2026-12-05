---
title: "Send unclear names to a person"
description: "Accept a result automatically only when it is clear, and queue the rest for review."
demo: review-queue
category: cleanup
order: 3
uses: [position, baseName]
---

## How it works

A result is clear when an entity type was found at exactly one end and a name remains:

- `position` is `prefix` or `suffix`,
- `baseName` is not empty.

Everything else goes to a person: `none` (no entity type, or one in the middle of the name), `ambiguous` (entity types at both ends) and an entity type alone such as `株式会社`.

## In each language

::code-group

```js [Node.js]
import { analyze } from "kaisha-name";

function needsReview(r) {
  return r.position === "none" || r.position === "ambiguous" || r.baseName === "";
}

for (const name of ["株式会社 青葉商事", "青葉（株）商事", "（株）青葉（同）", "株式会社"]) {
  const r = analyze(name);
  console.log(needsReview(r) ? "review" : "accept", r.normalized);
}
```

```python [Python]
from kaisha_name import analyze


def needs_review(r):
    return r.position in ("none", "ambiguous") or r.base_name == ""


for name in ["株式会社 青葉商事", "青葉（株）商事", "（株）青葉（同）", "株式会社"]:
    r = analyze(name)
    print("review" if needs_review(r) else "accept", r.normalized)
```

```java [Java]
import jp.kurashina.kaishaname.KaishaName;
import jp.kurashina.kaishaname.KaishaName.Position;
import java.util.Arrays;

public class Review {
  static boolean needsReview(KaishaName.Result r) {
    return r.getPosition() == Position.NONE || r.getPosition() == Position.AMBIGUOUS || r.getBaseName().isEmpty();
  }

  public static void main(String[] args) {
    for (String name : Arrays.asList("株式会社 青葉商事", "青葉（株）商事", "（株）青葉（同）", "株式会社")) {
      KaishaName.Result r = KaishaName.analyze(name);
      System.out.println((needsReview(r) ? "review" : "accept") + " " + r.getNormalized());
    }
  }
}
```

::

Output:

```text
accept 株式会社青葉商事
review 青葉（株）商事
review （株）青葉（同）
review 株式会社
```
