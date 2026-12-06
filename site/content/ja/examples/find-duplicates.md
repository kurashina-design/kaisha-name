---
title: "重複した取引先を見つける"
description: "（株） 青葉商事、㈱青葉商事、株式会社青葉商事 は同じ商号の書き方違いです。正規化名でまとめます。"
demo: find-duplicates
category: cleanup
order: 2
uses: [normalized]
---

## しくみ

`normalized` をまとめるときのキーにします。法人格の書き方が違っても、同じグループに入ります。

前株と後株はあえて分けます。`株式会社青葉商事` と `青葉商事株式会社` は別の商号で、別の会社のこともあります。データの中で混ざっている場合は、`baseName` と `corporateType` で比べ、最後は人が確かめてください。

`若葉企画` のように法人格がない名前も、`合同会社若葉企画` とは別に扱います。

## 各言語で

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

出力:

```text
株式会社青葉商事 2
青葉商事株式会社 2
```
