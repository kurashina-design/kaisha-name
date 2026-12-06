# kaisha-name への貢献

kaisha-name への貢献をご検討いただき、ありがとうございます。Issue と pull request は、日本語でも英語でも受け付けます。

判定の規則を変えるなど大きな作業を始める前に、Issue を作成して範囲と進め方をご相談ください。1つの pull request は1つの目的に絞ってください。

## 貢献に適用されるライセンス

kaisha-name は [Apache License 2.0](LICENSE) で公開しています。貢献を提出することにより、別の書面による合意が明示的に適用されない限り、その貢献を Apache License 2.0 で提供することに同意したものとします（ライセンスの第5条）。また、その条件で貢献を提出する権利を持つことを確認したものとします。

このプロジェクトでは、Contributor License Agreement（CLA）や Developer Certificate of Origin（DCO）の署名を求めません。貢献部分の著作権は貢献者が保持します。貢献はリポジトリの履歴で記録し、`NOTICE` の著作権表示にはプロジェクトの著作権者のみを記載します。共通する考え方は [Kurashina Design オープンソース方針](https://github.com/kurashina-design/.github/blob/main/OPEN_SOURCE_POLICY.ja.md)を参照してください。

他のオープンソースプロジェクトのコードを複製または改変して取り込む場合は、該当する各ファイルの先頭に元の著作権表示とライセンス本文を残し、pull request でお知らせください。メンテナーが `THIRD_PARTY_NOTICES.md` に記録し、パッケージに同梱します。

## リポジトリの構成

- `spec/rules.tsv` — 法人格と表記のルール（3言語で共有）
- `spec/normalization.md` — 変換仕様
- `tests/cases.json`、`tests/check.py` — 3言語共通のテストケースと、配布物を検証するスクリプト
- `java`、`node`、`python` — 各言語のライブラリ
- `site` — 英語と日本語のウェブサイトとドキュメント

## 変更のしかた

- Java・TypeScript・Python で API と動作をそろえてください。1つの言語を変更する場合、通常はほかの2言語にも同じ変更が必要です。
- 判定を変えるときは、`spec/normalization.md`、`spec/rules.tsv`、`tests/cases.json` を一緒に更新してください。`spec/rules.tsv` を変えたら `python/src/kaisha_name/rules.tsv` にコピーしてください。
- 実行時の依存を追加しないでください。各ライブラリはオフラインで動きます。
- 対応バージョン（Java 8、Node.js 22、Python 3.11）を保ってください。変更する場合は、先に Issue で相談してください。
- 文書は、ウェブサイトの `site/content/en` と `site/content/ja` を同じ変更で更新してください。

## 確認

リポジトリ直下で、各言語の配布物をビルドして共通ケースを検証してください。手順は [README の「ローカルビルドと検証」](README.md#ローカルビルドと検証)にあります。すべての pull request で、GitHub Actions が同じ確認を実行します。

## Pull request

- 何をなぜ変更したかを書き、関連する Issue へリンクしてください。
- 版番号は変更しないでください。メンテナーがリリース時に設定します。
- コミット、タグ、pull request に AI ツールの署名（`Co-Authored-By: Claude` の行や「Generated with …」の行など）を入れないでください。AI ツールの名義でコミットすることもしないでください。見つかると Attribution の確認が失敗します。

## セキュリティ上の問題の報告

セキュリティ上の脆弱性は、公開 Issue で報告しないでください。このリポジトリの **Security** タブにある、GitHub の非公開の脆弱性報告機能を使ってください。

## リリース

パッケージの公開はメンテナーが行います。
