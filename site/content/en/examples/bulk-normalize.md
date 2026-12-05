---
title: "Normalize a CSV column"
description: "Paste company names one per line and get the normalized name, entity type and position for each."
demo: bulk-normalize
category: cleanup
order: 1
uses: [normalized, corporateType, position]
---

## How it works

Call `analyze()` once per name. Keep `original` next to the result when you import: it lets a person check any row later.

- `prefix` and `suffix` rows are safe to replace with `normalized`.
- `none` means no entity type was found at either end. `normalized` is the name with the outer whitespace removed.
- `ambiguous` means both ends look like an entity type. Nothing is changed, so look at these rows yourself.

Spellings inside the name, such as `青葉（株）商事`, are never changed.

## In each language

::code-group

```js [Node.js]
import { analyze } from "kaisha-name";

for (const name of ["（株） 青葉商事", "青葉商事(株）", "（株）青葉（同）"]) {
  const r = analyze(name);
  console.log([r.normalized, r.corporateType ?? "", r.position].join("\t"));
}
```

```python [Python]
from kaisha_name import analyze

for name in ["（株） 青葉商事", "青葉商事(株）", "（株）青葉（同）"]:
    r = analyze(name)
    print("\t".join([r.normalized, r.corporate_type or "", r.position]))
```

```java [Java]
import jp.kurashina.kaishaname.KaishaName;
import java.util.Arrays;

public class Bulk {
  public static void main(String[] args) {
    for (String name : Arrays.asList("（株） 青葉商事", "青葉商事(株）", "（株）青葉（同）")) {
      KaishaName.Result r = KaishaName.analyze(name);
      String type = r.getCorporateType() == null ? "" : r.getCorporateType();
      System.out.println(r.getNormalized() + "\t" + type + "\t" + r.getPosition().name().toLowerCase());
    }
  }
}
```

::

Output:

```text
株式会社青葉商事	株式会社	prefix
青葉商事株式会社	株式会社	suffix
（株）青葉（同）		ambiguous
```
