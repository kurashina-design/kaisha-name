---
title: "CSV の列をまとめて整える"
description: "1行に1社ずつ貼り付けると、正規化名・法人格・位置を返します。"
demo: bulk-normalize
category: cleanup
order: 1
uses: [normalized, corporateType, position]
---

## しくみ

1社ごとに `analyze()` を呼びます。取り込むときは `original` も結果と並べて残しておくと、あとから人が確かめられます。

- `prefix` と `suffix` の行は、`normalized` に置き換えて問題ありません。
- `none` は、法人格が見つからなかった行です。`normalized` は前後の空白を取り除いた名前です。
- `ambiguous` は、法人格か商号の終わりを決められない行です。法人格が分かる場合も、人が確かめてください。

`小林建設株式会社 介護サポート九州` のように商号の後ろに事業所名などが続くときは、続く部分を `trailing` に返します。どこで区切るかは[判定のルール](/ja/docs/rules)にあります。

## 各言語で

::code-group

```js [Node.js]
import { analyze } from "@kurashina-design/kaisha-name";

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

出力:

```text
株式会社青葉商事	株式会社	prefix
青葉商事株式会社	株式会社	suffix
（株）青葉（同）		ambiguous
```
