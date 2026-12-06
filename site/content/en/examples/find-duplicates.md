---
title: "Find duplicate customers"
description: "（株） 青葉商事, ㈱青葉商事 and 株式会社青葉商事 are the same name written differently. Group records by their normalized name."
demo: find-duplicates
category: cleanup
order: 2
uses: [normalized]
---

## How it works

Use `normalized` as the grouping key. Different spellings of the entity type end up in the same group.

前株 and 後株 stay apart on purpose: `株式会社青葉商事` and `青葉商事株式会社` are different registered names, and they can be different companies. If your data mixes them up, compare `baseName` and `corporateType` instead, and let a person confirm.

A name without an entity type, such as `若葉企画`, is also kept apart from `合同会社若葉企画`.

## In each language

::code-group

```js [Node.js]
import { analyze } from "@kurashina-design/kaisha-name";

const names = ["（株） 青葉商事", "㈱青葉商事", "青葉商事(株)", "青葉商事株式会社"];
const groups = Map.groupBy(names, (name) => analyze(name).normalized);
for (const [normalized, list] of groups) console.log(normalized, list.length);
```

```python [Python]
from collections import defaultdict
from kaisha_name import analyze

names = ["（株） 青葉商事", "㈱青葉商事", "青葉商事(株)", "青葉商事株式会社"]
groups = defaultdict(list)
for name in names:
    groups[analyze(name).normalized].append(name)
for normalized, items in groups.items():
    print(normalized, len(items))
```

```java [Java]
import jp.kurashina.kaishaname.KaishaName;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class Dup {
  public static void main(String[] args) {
    List<String> names = Arrays.asList("（株） 青葉商事", "㈱青葉商事", "青葉商事(株)", "青葉商事株式会社");
    Map<String, List<String>> groups = new LinkedHashMap<>();
    for (String name : names) {
      groups.computeIfAbsent(KaishaName.analyze(name).getNormalized(), k -> new ArrayList<>()).add(name);
    }
    groups.forEach((normalized, items) -> System.out.println(normalized + " " + items.size()));
  }
}
```

::

Output:

```text
株式会社青葉商事 2
青葉商事株式会社 2
```
