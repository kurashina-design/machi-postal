# machi-postal

[English](README.md)

日本の郵便番号から住所を調べ、入力フォームの住所を補完するライブラリです。Java 8 以上、Node.js 22 以上（TypeScript の型定義付き）、Python 3.9 以上に対応し、オフラインで動きます。Kurashina Design が開発しています。どのパッケージにも、日本郵便の公式データから作った同じデータが入っています。ほかのライブラリには依存せず、外部への通信もしません。

## 特長

- **確実なところまでを補完します。** 1つの郵便番号が、複数の町域や市区町村、ときには複数の都道府県にまたがることがあります。`autocomplete` は全候補に共通する部分だけを返すので、利用者が誤った補完を直す手間がありません。
- **公式データの文言を、フォーム向けに整えます。** 「以下に掲載がない場合」のような説明文や、「（１〜４丁目）」のような範囲は、入力欄に入りません。
- **原文も確認できます。** `lookup` は、事業所の個別郵便番号も含めて、収録された内容を原文のまま全件返します。
- **普段の書き方のまま受け付けます。** `100-0001` だけでなく、`１００－０００１` や `〒100-0001` でも検索できます。

## 導入

```sh
npm install @kurashina-design/machi-postal     # Node.js
python3 -m pip install machi-postal            # Python
```

```xml
<!-- Maven -->
<dependency>
  <groupId>jp.kurashina</groupId>
  <artifactId>machi-postal</artifactId>
  <version>1.20261130.0</version>
</dependency>
```

Java では、[Maven Central](https://central.sonatype.com/artifact/jp.kurashina/machi-postal) にある最新の版を指定してください。最新のデータが入っています。

## 使い方

### 住所フォームを補完する

```js
const { autocomplete, lookup } = require("@kurashina-design/machi-postal");

// 町域まで決まる
autocomplete("100-0001");
// { prefecture: "東京都", city: "千代田区", town: "千代田", emptyReason: null }

// 複数の町域があるので、町域は空文字
autocomplete("011-0951");
// { prefecture: "秋田県", city: "秋田市", town: "", emptyReason: "multiple_towns" }

// 未登録の番号、不正な形式
autocomplete("000-0000");
// null
```

`emptyReason` は、最初の空欄がなぜ空なのかを示します。フォームの案内を出し分けるのに使えます。

| `emptyReason` | 意味 | 例 |
|---|---|---|
| `null` | すべての項目が決まった | `100-0001` |
| `"no_town"` | 公式データに町域名がない。利用者に入力してもらう | `060-0000` |
| `"multiple_towns"` | 町域が複数ある | `011-0951` |
| `"multiple_cities"` | 市区町村が複数ある。`town` も空 | `004-0000` |
| `"multiple_prefectures"` | 都道府県が複数ある。すべての項目が空 | `498-0000` |

`null` は、住所が最後まで決まったという意味ではありません。丁目や番地は、続けて入力してもらってください。たとえば `170-0014` の原文は「池袋（１丁目）」ですが、`town` は「池袋」です。

市区町村や都道府県が複数あるときは、選択肢にする候補を `lookup` で取得します。

```js
if (autocomplete("004-0000")?.emptyReason === "multiple_cities") {
  [...new Set(lookup("004-0000").map(address => address.city))];
  // [ "札幌市厚別区", "札幌市清田区" ]
}
```

町域が複数あるとき、`lookup` が返すのは原文なので、そのまま選択肢になるとは限りません。範囲の説明が付くことや、`441-1324` の「井道、奥井道、内井道」のように1件に複数の町域が並ぶことがあります。原文を手がかりとして見せ、町域は入力してもらってください。

決まらない項目は空文字です。利用者が入力済みの内容を、空文字で上書きしないようにしてください。特定階のあるビルでは、`town` に「中央アエル１階」のように建物名と階が入ることがあります。

### 収録内容をすべて調べる

```js
const { lookup } = require("@kurashina-design/machi-postal");

// 一般の住所
lookup("100-0001");
// [ { prefecture: "東京都", city: "千代田区", town: "千代田", businessName: null, street: null } ]

// 事業所の個別郵便番号
lookup("060-8621");
// [ { prefecture: "北海道", city: "札幌市中央区", town: "北一条西",
//     businessName: "株式会社　日本経済新聞社　札幌支社", street: "６丁目１－２アーバンネット札幌ビル２Ｆ" } ]

// 原文は、町域名ではなく説明文のことがある
lookup("060-0000");
// [ { prefecture: "北海道", city: "札幌市中央区", town: "以下に掲載がない場合", businessName: null, street: null } ]

// 未登録の番号、不正な形式
lookup("000-0000");
// []
```

### 事業所検索

一般の住所では、事業所名と番地の項目は `null`（Python は `None`）です。番号を共有する事業所があるため、結果は全件を確認してください。町域や番地が原文で空欄の事業所では、空文字を返します。

| 言語 | 事業所名 | 番地・建物など |
|---|---|---|
| Node.js | `address.businessName` | `address.street` |
| Python | `address.business_name` | `address.street` |
| Java | `address.businessName()` | `address.street()` |

### Python

```python
from machi_postal import autocomplete, lookup

address = autocomplete("060-0000")
if address is not None:
    print(address.prefecture, address.city)  # 北海道 札幌市中央区

print(lookup("060-8621")[0].business_name)  # 株式会社　日本経済新聞社　札幌支社
```

空欄の理由は `address.empty_reason` で、値は Node.js と同じ文字列か `None` です。

### Java

```java
import jp.kurashina.machipostal.Postal;

Postal.autocomplete("060-0000").ifPresent(address ->
    System.out.println(address.prefecture() + " " + address.city())); // 北海道 札幌市中央区

System.out.println(Postal.lookup("060-8621").get(0).businessName()); // 株式会社　日本経済新聞社　札幌支社
```

`autocomplete` は `Optional` を返します。空欄の理由は `emptyReason()` で、`Postal.EmptyReason` の `MULTIPLE_CITIES` などか `null` です。

## 受け付ける入力

| 渡す値 | 結果 |
|---|---|
| `1000001`、`100-0001` | 検索する |
| 全角の `１００－０００１`、`〒100-0001`、前後に空白がある文字列 | 同じ番号として検索する |
| 形式が不正な文字列、未登録の番号 | 該当なし |
| `null`、`undefined`、`None` | 空欄とみなして該当なし |
| 数値など文字列以外 | Node.js と Python では `TypeError`（数値にすると先頭のゼロが失われるため） |

該当なしのとき、`lookup` は空のリストを、`autocomplete` は `null`、`None`、または空の `Optional` を返します。

## データ

日本郵便の[住所の郵便番号](https://www.post.japanpost.jp/service/search/zipcode/download/utf-zip.html)と[事業所の個別郵便番号](https://www.post.japanpost.jp/service/search/zipcode/download/office/index-zip.html)のデータを加工して同梱しています。どちらも、日本郵便は著作権を主張していません。出典と加工の内容は [NOTICE](NOTICE) に記載しています。

補完の結果は、入力の続きを助けるためのものです。住所の実在や、郵便物が届くことを保証するものではありません。machi-postal は日本郵便とは関係のない、独立したプロジェクトです。

### データ更新

GitHub Actions が毎月、新しいデータを確認します。導入済みのパッケージは自動では更新されません。新しいデータは、新しい版で届きます。版番号の真ん中の数字は、日本郵便がデータを公表した日です。たとえば `1.20261130.0` には、2026年11月30日公表のデータが入っています。

手元で更新するときは、上の2つのページから ZIP をダウンロードし、ルートで次を実行します。町域の加工ルールは [postal_rules.py](postal_rules.py) にあります。

```sh
python3 update.py utf_ken_all.zip jigyosyo.zip
sh tests/check.sh
```

## ソースからビルドする

ルートで実行します。Java のビルドには JDK 9 以上と Maven が必要です。

```sh
mvn clean package            # Java：target/machi-postal-*.jar
npm pack                     # Node.js：npm で導入できる .tgz
python3 -m pip install .     # Python
sh tests/check.sh            # 3言語で全番号をテスト
```

各版の変更は [CHANGELOG.ja.md](CHANGELOG.ja.md) に記録しています。

## ライセンス

[MIT License](LICENSE)。すべてのプロジェクトに共通する考え方は、[Kurashina Design オープンソース方針](https://github.com/kurashina-design/.github/blob/main/OPEN_SOURCE_POLICY.ja.md)を参照してください。
