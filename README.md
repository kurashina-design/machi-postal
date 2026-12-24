# machi-postal

kurashina-design の machi シリーズ向けに、日本の郵便番号から住所候補をオフラインで検索するライブラリです。

Java・Python・Node.js に対応しています。開発中のため、パッケージレジストリにはまだ公開していません。以下の例ではリポジトリ内のコードを使用します。

| 目的 | API | 戻り値 |
|---|---|---|
| お問い合わせフォームの住所を補完する | `autocomplete(code)` | 全候補で確定できる住所を1件。都道府県も確定できなければ値なし |
| 利用者に住所を選んでもらう、原文を確認する | `lookup(code)` | 収録項目を原文のまま全件。該当なしは空リスト |

例えば `060-0000` は、`lookup()` では町域に「以下に掲載がない場合」を返します。`autocomplete()` は北海道・札幌市中央区までを返し、町域は空文字にします。

## 使い方

どちらのAPIにも郵便番号を文字列で渡します。

| 渡す値 | 結果 |
|---|---|
| `1000001`、`100-0001` | 検索する |
| `１００－０００１`（全角の数字とハイフン）、`〒100-0001`、前後に空白がある文字列 | 上と同じ番号として検索する |
| 桁数が違うなど形式が不正な文字列、未登録の番号 | 該当なし |
| `null`、`None`、`undefined` | 空欄とみなして該当なし |
| 数値など文字列以外 | Python と Node.js では `TypeError`（数値にすると先頭のゼロが失われるため） |

`lookup()` の戻り値は都道府県、市区町村、町域、事業所名、番地を持つ候補のリストです。該当なしは空のリストです。

### Java 8 以上

ビルドには JDK 9 以上が必要です。ルートで `mvn clean package` を実行し、生成された JAR をクラスパスに追加します。

```java
import java.util.List;
import jp.kurashina.machipostal.Postal;

List<Postal.Address> addresses = Postal.lookup("100-0001");
System.out.println(addresses.get(0).town()); // 千代田
```

### Python 3.9 以上

ルートで直接インポートできます。別の環境では `python3 -m pip install .` で導入します。

```python
from machi_postal import lookup
print(lookup("1000001")[0].town)  # 千代田
```

### Node.js

ルートから実行する例です。

```js
const { lookup } = require('.')
console.log(lookup('0040000').map(a => a.city)) // 札幌市厚別区、札幌市清田区
```

## フォームへの住所補完

`autocomplete()` は都道府県・市区町村・町域の3項目を返します。確定できない項目は空文字です。都道府県も決められない場合、該当なしの場合は値を返しません（Javaは `Optional.empty()`、Pythonは `None`、Node.jsは `null`）。

```java
Postal.autocomplete("001-0010").ifPresent(a -> System.out.println(a.town())); // 北十条西
```

```python
from machi_postal import autocomplete
address = autocomplete("060-0000")
if address is not None:
    print(address.city, address.town)  # 札幌市中央区、町域は空文字
```

```js
const { autocomplete } = require('.')
console.log(autocomplete('011-0951'))
// { prefecture: '秋田県', city: '秋田市', town: '' }
```

- 全候補で一致する項目までを返します。例として `004-0000` は北海道まで、`498-0000` は補完なしです。
- 「以下に掲載がない場合」などの説明文や丁目範囲は入力しません。特定階のあるビルでは町域に建物名と階数を含むことがあります。事業所名と番地は返しません。
- 空文字で手入力を上書きしないようにしてください。候補選択や原文確認には `lookup()` を使用できます。

## 事業所検索

`lookup("060-8621")` のように事業所の個別郵便番号も検索できます。番号を共有する事業所があるため、結果は全件確認してください。

| 言語 | 事業所名 | 番地・建物など |
|---|---|---|
| Java | `address.businessName()` | `address.street()` |
| Python | `address.business_name` | `address.street` |
| Node.js | `address.businessName` | `address.street` |

一般の住所では、どちらの項目も `null`（Python は `None`）です。事業所かどうかは、事業所名が `null` かどうかで判別できます。事業所の町域や番地が原文で空欄なら空文字を返します。

## データ更新

日本郵便の[全国版CSV](https://www.post.japanpost.jp/service/search/zipcode/download/utf-zip.html)と[事業所の個別郵便番号](https://www.post.japanpost.jp/service/search/zipcode/download/office/index-zip.html)を加工し、3言語の配布物に同梱します。

GitHub Actions は毎月2日 06時17分（日本時間）に実行予定です。Actions の「Update postal data」から手動実行もできます。既定ブランチでは検証後に差分がある場合だけ TSV を自動コミットします。GitHub Actions による既定ブランチへの直接 push が許可されている必要があります。公開リポジトリでは長期の無活動によるスケジュール停止に注意してください。

更新対象はリポジトリ内のデータです。利用中の成果物への反映には再ビルドや再インストールが必要です。レジストリへの公開は行いません。

ローカルでは全国版と事業所の両ZIPをダウンロードし、ルートから次を実行します。

```sh
python3 update.py utf_ken_all.zip jigyosyo.zip
sh tests/check.sh
```

## 関連ファイル

- [町域の加工ルール](postal_rules.py)
- [補完結果の代表例40件](tests/cases.tsv)

## ライセンス

[MIT License](LICENSE)。ライセンスの考え方は [Kurashina Design オープンソース方針](https://github.com/kurashina-design/.github/blob/main/OPEN_SOURCE_POLICY.ja.md)を参照してください。
