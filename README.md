# kaisha-name

日本の会社名・法人名の表記ゆれを整え、法人格を取り出すライブラリ。

株式会社・合同会社のほか、学校法人、医療法人、一般社団法人、各種の協同組合とその連合会、信用金庫・信用組合・労働金庫、士業法人、土地改良区、商工会、健康保険組合などを扱います。`株式會社` のような旧字体の表記も認識します。`（株）`、`㈱`、`(一社)`、`(医)`、`(特非)` などの略称は正式な法人格に展開します。括弧は全角・半角とその混在に対応します。CSV 取り込みや取引先マスターの整形をローカルで実行できます。

## 利用例

### Java

[Maven Central](https://central.sonatype.com/artifact/jp.kurashina/kaisha-name) で公開しています。

```xml
<dependency>
  <groupId>jp.kurashina</groupId>
  <artifactId>kaisha-name</artifactId>
  <version>0.6.0</version>
</dependency>
```

```java
import jp.kurashina.kaishaname.KaishaName;

KaishaName.Result result = KaishaName.analyze("（株） 青葉商事");
System.out.println(result.getNormalized());    // 株式会社青葉商事
System.out.println(result.getCorporateType()); // 株式会社
System.out.println(result.getBaseName());      // 青葉商事
System.out.println(result.getPosition());      // PREFIX
```

### Node.js

[npm](https://www.npmjs.com/package/@kurashina-design/kaisha-name) で公開しています。型定義を同梱した ES モジュールです。

```sh
npm install @kurashina-design/kaisha-name
```

```typescript
import { analyze } from "@kurashina-design/kaisha-name";

const result = analyze("青葉商事（株）");
// { original: "青葉商事（株）", normalized: "青葉商事株式会社",
//   corporateType: "株式会社", baseName: "青葉商事", trailing: null, position: "suffix" }
```

### Python

[PyPI](https://pypi.org/project/kaisha-name/) で公開しています。

```sh
pip install kaisha-name
```

```python
from kaisha_name import analyze

result = analyze("学校法人　青葉学園")
print(result.normalized)      # 学校法人青葉学園
print(result.corporate_type)  # 学校法人
print(result.base_name)       # 青葉学園
print(result.position)        # prefix
```

### 戻り値

| 項目 | 内容 |
| --- | --- |
| `original` | 元の入力 |
| `normalized` | 法人格を正式名に展開し、元の位置に置いた名前 |
| `corporateType` | 法人格。見つからないか1つに決められない場合は null |
| `baseName` | 法人格を除いた名前。`middle` では法人格を含む名前全体 |
| `trailing` | 商号の後ろに続く部分。`小林建設株式会社介護サポート九州` の `介護サポート九州` など。事業所名や支店名であることが多いが、意味は判定しない。ない場合は null |
| `position` | `prefix`（前株）、`suffix`（後株）、`middle`（一覧にある登記名の途中）、`none`、`ambiguous` |

`ambiguous` は、法人格が決められない場合と、前株で商号の終わりが決められない場合に返ります。後者は法人格を保持します。どちらも人による確認の候補です。

Python では `corporate_type`・`base_name`、Java ではゲッターと列挙型 `Position` を使います。
`trailing` を区切る規則とその根拠は[変換仕様](spec/normalization.md)にあります。区切りを使わない場合は `normalized` を使ってください。

## 対応環境

最低対応バージョンと、表に示す新しいバージョンを CI の対象にします。方針の確認日は 2026-12-03 です。Java のビルドには JDK 21 を使用し、Java 8 の標準 API とクラスファイル形式を対象にコンパイルします。

| 言語 | 最低対応 | CI の対象 |
| --- | --- | --- |
| Java | 8 | 8、21 |
| Node.js | 22 | 22、24 |
| Python | 3.11 | 3.11、3.14 |

## 変換仕様

[変換仕様と入出力例](spec/normalization.md)に、空白の範囲、最長一致、両端一致、空入力の扱いを記載しています。
全角・半角は変えません。そろえたいときは、先に Unicode の NFKC をかけてください。3言語とも標準の機能（Java `Normalizer.normalize(s, Normalizer.Form.NFKC)`、Node.js `s.normalize("NFKC")`、Python `unicodedata.normalize("NFKC", s)`）で同じ結果になります。法人格の表記と登記名の例外一覧は、NFKC をかけた後の形にも一致します。ただし、`①` が `1` になるなど別の文字に変わると、前株の商号を区切る位置が変わることがあります。
[法人格ルール](spec/rules.tsv)、[登記名の例外一覧](spec/registered.tsv)、[共通テストデータ](tests/cases.json)は3言語で共通です。

例外一覧の出典は [国税庁法人番号公表サイト（国税庁）](https://www.houjin-bangou.nta.go.jp/) です。国税庁法人番号公表サイトの法人番号データ（2026-11-30版）を加工して作成し、[公共データ利用規約（第1.0版）](https://www.houjin-bangou.nta.go.jp/riyokiyaku/)に従って利用しています。
変更時は Python の配布用コピーにも `cp spec/rules.tsv python/src/kaisha_name/rules.tsv` で反映してください。
`LICENSE` と `NOTICE` を変えたときは `cp LICENSE NOTICE python/` で反映してください。
テストは配布物に含まれるルール、`LICENSE`、`NOTICE` を元ファイルと照合します。

## ローカルビルドと検証

リポジトリのルートで実行します。Java 8 で検証するときは `--java` に Java 8 の実行ファイルを指定します。

```sh
mvn -f java/pom.xml verify
python3 tests/check.py java java/target/kaisha-name-0.6.0.jar

(cd node && npm ci && npm pack)
python3 tests/check.py node node/kurashina-design-kaisha-name-0.6.0.tgz

python3 -m venv .venv
.venv/bin/python -m pip wheel --no-deps ./python -w dist
.venv/bin/python -m pip install --no-deps dist/kaisha_name-0.6.0-py3-none-any.whl
.venv/bin/python tests/check.py python
```

## リリース

1. `node/package.json`（と `package-lock.json`）、`python/pyproject.toml`、`java/pom.xml` のバージョンを同じ番号に上げる。`python3 tests/check_version.py` で揃っていることを確かめる。README とサイトの getting-started（英日）にある Maven の `<version>` も合わせる。
2. main に push し、CI が成功することを確かめる。
3. そのコミットに `v` を付けたタグ（例 `v0.1.0`）を付けて push する。
4. Actions の [Release](.github/workflows/release.yml) を、「Use workflow from」でタグを選び、公開先（`testpypi`、`pypi`、`npm`）を選んで実行する。タグでないと止まる。どの公開先でも、3言語の配布物を作り、最低対応バージョンで共通ケースを検証してから、公開先と同じ名前の環境の承認を待って公開する。
5. Maven Central は、タグのクリーンなチェックアウトで `mvn -B -P central-release -f java/pom.xml clean deploy` を実行し、検証済みのデプロイを [Central Portal](https://central.sonatype.com/) で確かめてから Publish する。

TestPyPI、PyPI、npm は Trusted Publishing を使うため、トークンを保存しません。npm の最初の版は、パッケージがまだないため Trusted Publishing を登録できず、手元から `npm publish --access public` で公開します。Maven Central のトークンと署名鍵は、公開する人の手元（`~/.m2/settings.xml` と gpg-agent）にだけ置きます。

## バージョン

Java・Node.js・Python の3つのパッケージは、同じバージョン番号で公開します。番号は [Semantic Versioning](https://semver.org/lang/ja/) に従います。

| 変更 | 上げる番号 | 例 |
| --- | --- | --- |
| 互換性を壊す変更：API の変更（関数や項目の削除・改名、戻り値の形の変更）と、判定方法の変更（空白の範囲、最長一致、両端の扱いなど、[変換仕様](spec/normalization.md)の手順の変更、既存の表記の展開先の変更・削除） | メジャー | 1.4.0 → 2.0.0 |
| 機能の追加と、[法人格ルール](spec/rules.tsv)への法人格・表記の追加 | マイナー | 1.4.0 → 1.5.0 |
| 仕様どおりに動くようにするバグ修正、文書の修正 | パッチ | 1.4.0 → 1.4.1 |

- 表記を追加すると、それまで `none` だった入力が `prefix`・`suffix`・`ambiguous` に変わることがあります。追加した表記はリリースノートに一覧にします。
- 1.0.0 より前（0.x）は、互換性を壊す変更もマイナーの番号で公開します。Semantic Versioning の 0.x の扱いです。

## サポート

- 個人のプロジェクトでの利用を中心に、可能な範囲で保守します。
- Issue と pull request を歓迎します。ただし、対応するかどうかと、その時期は保証しません。
- 最低対応バージョンは「対応環境」の表のとおりです。変えるときは、マイナー以上の番号で公開し、リリースノートに書きます。

## 免責

- 会社名の表記を規則に従って整え、規則で扱えない一部の登記名の判定を、同梱の例外一覧で補います。登記情報との照合や、2つの名前が同じ会社かどうかの判断は行いません。`trailing` が null でない結果は推測を含むため、データ取り込み時に人の確認に回す判断材料にできます。
- 結果を法的な判断（商号の同一性、登記の可否など）に使わないでください。[変換仕様](spec/normalization.md)の法令調査は、規則を決めるための参考です。
- ソフトウェアは [Apache License 2.0](LICENSE) の条件で、現状のまま提供します。

## ライセンス

[Apache License 2.0](LICENSE) で提供します。名前とロゴの扱いは [NOTICE](NOTICE) を参照してください。貢献の条件は [CONTRIBUTING.md](CONTRIBUTING.md)、共通する考え方は [Kurashina Design オープンソース方針](https://github.com/kurashina-design/.github/blob/main/OPEN_SOURCE_POLICY.ja.md)にあります。
