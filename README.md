# kaisha-name

日本の会社名・法人名の表記ゆれを整え、法人格を取り出すライブラリ。

株式会社・合同会社のほか、学校法人、医療法人、一般社団法人などを扱います。`（株）`、`㈱`、`(一社)`、`(医)`、`(特非)` などの略称は正式な法人格に展開します。括弧は全角・半角とその混在に対応します。CSV 取り込みや取引先マスターの整形をローカルで実行できます。

## 利用例

### Java

Maven Central への公開候補は `jp.kurashina:kaisha-name:0.1.0` です。

```java
import jp.kurashina.kaishaname.KaishaName;

KaishaName.Result result = KaishaName.analyze("（株） 青葉商事");
System.out.println(result.getNormalized());    // 株式会社青葉商事
System.out.println(result.getCorporateType()); // 株式会社
System.out.println(result.getBaseName());      // 青葉商事
System.out.println(result.getPosition());      // PREFIX
```

### Node.js

npm への公開候補は `kaisha-name` です。型定義を同梱した ES モジュールを配布します。

```typescript
import { analyze } from "kaisha-name";

const result = analyze("青葉商事（株）");
// { original: "青葉商事（株）", normalized: "青葉商事株式会社",
//   corporateType: "株式会社", baseName: "青葉商事", position: "suffix" }
```

### Python

PyPI への公開候補は `kaisha-name` です。

```python
from kaisha_name import analyze

result = analyze("学校法人　青葉学園")
print(result.normalized)      # 学校法人青葉学園
print(result.corporate_type)  # 学校法人
print(result.base_name)       # 青葉学園
print(result.position)        # prefix
```

## 対応環境

最低対応バージョンと、表に示す新しいバージョンを CI の対象にします。方針の確認日は 2026-12-03 です。Java のビルドには JDK 21 を使用し、Java 8 の標準 API とクラスファイル形式を対象にコンパイルします。

| 言語 | 最低対応 | CI の対象 |
| --- | --- | --- |
| Java | 8 | 8、21 |
| Node.js | 22 | 22、24 |
| Python | 3.11 | 3.11、3.14 |

## 変換仕様

[変換仕様と入出力例](spec/normalization.md)に、空白の範囲、最長一致、両端一致、空入力の扱いを記載しています。
[法人格ルール](spec/rules.tsv)と[共通テストデータ](tests/cases.json)は3言語で共通です。
変更時は Python の配布用コピーにも `cp spec/rules.tsv python/src/kaisha_name/rules.tsv` で反映してください。
`LICENSE` と `NOTICE` を変えたときは `cp LICENSE NOTICE python/` で反映してください。
テストは配布物に含まれるルール、`LICENSE`、`NOTICE` を元ファイルと照合します。

## ローカルビルドと検証

リポジトリのルートで実行します。Java 8 で検証するときは `--java` に Java 8 の実行ファイルを指定します。

```sh
mvn -f java/pom.xml verify
python3 tests/check.py java java/target/kaisha-name-0.1.0.jar

(cd node && npm ci && npm pack)
python3 tests/check.py node node/kaisha-name-0.1.0.tgz

python3 -m venv .venv
.venv/bin/python -m pip wheel --no-deps ./python -w dist
.venv/bin/python -m pip install --no-deps dist/kaisha_name-0.1.0-py3-none-any.whl
.venv/bin/python tests/check.py python
```

## ライセンス

[Apache License 2.0](LICENSE) で提供します。名前とロゴの扱いは [NOTICE](NOTICE) を参照してください。
