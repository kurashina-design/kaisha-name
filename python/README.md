# kaisha-name

日本の会社名・法人名の表記ゆれを整え、法人格を取り出すライブラリ。

株式会社・合同会社のほか、学校法人、医療法人、一般社団法人、各種の協同組合とその連合会、信用金庫・信用組合・労働金庫、士業法人、土地改良区、商工会、健康保険組合などを扱います。`株式會社` のような旧字体の表記も認識します。`（株）`、`㈱`、`(一社)`、`(医)`、`(特非)` などの略称は正式な法人格に展開します。括弧は全角・半角とその混在に対応します。処理はローカルで完結します。

```sh
pip install kaisha-name
```

```python
from kaisha_name import analyze

result = analyze("学校法人　青葉学園")
print(result.normalized)      # 学校法人青葉学園
print(result.corporate_type)  # 学校法人
print(result.base_name)       # 青葉学園
print(result.trailing)        # None
print(result.position)        # prefix
```

会社名の後ろに事業所名などが続く入力（`小林建設株式会社介護サポート九州`）では、続く部分を `trailing` に返します。`position` は `prefix`、`suffix`、`middle`、`none`、`ambiguous` のいずれかです。文字列以外を渡すと `TypeError` を送出します。Python 3.11 以降に対応します。

`ambiguous` は法人格を決められない場合と、前株で商号の終わりを決められない場合に返ります。後者は `corporate_type` を保持します。

登記名の例外一覧で法人格が名前の途中にある場合は `middle` を返し、`base_name` に法人格を含む名前全体を残します。

変換仕様、Java 版と Node.js 版は [GitHub リポジトリ](https://github.com/kurashina-design/kaisha-name) を参照してください。

Apache License 2.0
