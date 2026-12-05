---
title: "判断に迷う名前を人に回す"
description: "はっきりした結果だけを自動で受け入れ、残りは確認待ちにします。"
demo: review-queue
category: cleanup
order: 3
uses: [position, baseName]
---

## しくみ

次の2つを満たせば、結果ははっきりしています。

- `position` が `prefix` か `suffix`
- `baseName` が空でない

それ以外は人に回します。`none`（法人格がない、または名前の途中にある）、`ambiguous`（両端に法人格がある）、`株式会社` のような法人格だけの入力です。

## 各言語で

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

出力:

```text
accept 株式会社青葉商事
review 青葉（株）商事
review （株）青葉（同）
review 株式会社
```
