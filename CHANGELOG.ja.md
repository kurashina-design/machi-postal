# 変更履歴

[English](CHANGELOG.md)

machi-postal の主な変更をここに記録します。Java・Node.js・Python のパッケージは、同じ版番号でそろえて公開します。

書式は [Keep a Changelog](https://keepachangelog.com/ja/1.1.0/) に、版番号は [セマンティックバージョニング](https://semver.org/lang/ja/) に従います。

- **メジャー** — API の互換性を壊す変更。
- **マイナー** — 機能の追加と、同梱する日本郵便のデータの更新。
- **パッチ** — 同梱のデータを変えない修正。

## [未公開]

### 追加

- `lookup`：郵便番号に収録された内容を、事業所の個別郵便番号も含めて全件返します。
- `autocomplete`：全候補に共通する部分の住所を返します。フォームの補完に使います。
- Java 8 以上、Node.js 22 以上（TypeScript の型定義付き）、Python 3.9 以上のパッケージ。同じデータを同梱し、ほかのライブラリには依存しません。
