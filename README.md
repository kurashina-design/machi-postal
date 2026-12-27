# machi-postal

[日本語](https://github.com/kurashina-design/machi-postal/blob/main/README.ja.md)

Offline Japanese postal code lookup and address autocomplete for Java 8+, Node.js 22+ (with TypeScript definitions), and Python 3.9+, by Kurashina Design. Each package bundles the same data, built from the official Japan Post files, and has no runtime dependencies. No request leaves your application.

## Features

- **Fills in only what is certain.** One postal code can cover several towns, cities, or even prefectures. `autocomplete` returns the part that every entry shares, so users never have to correct a wrong guess.
- **Cleans up the official text for forms.** Notices such as 以下に掲載がない場合 and ranges such as （１〜４丁目） never end up in an input field.
- **Keeps the original too.** `lookup` returns every entry as published, including the postal codes assigned to individual businesses.
- **Accepts what people type.** `１００－０００１` and `〒100-0001` work as well as `100-0001`.

## Installation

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

For Java, use the latest version on [Maven Central](https://central.sonatype.com/artifact/jp.kurashina/machi-postal), which has the latest data.

## Usage

### Fill in an address form

```js
const { autocomplete, lookup } = require("@kurashina-design/machi-postal");

// One town
autocomplete("100-0001");
// { prefecture: "東京都", city: "千代田区", town: "千代田", emptyReason: null }

// Several towns share this code, so the town is left empty
autocomplete("011-0951");
// { prefecture: "秋田県", city: "秋田市", town: "", emptyReason: "multiple_towns" }

// Unknown or malformed
autocomplete("000-0000");
// null
```

`emptyReason` says why the first empty field is empty, so the form can show the right hint.

| `emptyReason` | Meaning | Example |
|---|---|---|
| `null` | Every field is filled | `100-0001` |
| `"no_town"` | The Japan Post data names no town. Ask the user to type it | `060-0000` |
| `"multiple_towns"` | There are several towns | `011-0951` |
| `"multiple_cities"` | There are several cities. `town` is empty too | `004-0000` |
| `"multiple_prefectures"` | There are several prefectures. Every field is empty | `498-0000` |

`null` does not mean that the address is complete. The 丁目 and the rest still follow: `170-0014` gives 池袋, although the original text is 池袋（１丁目）.

For several cities or prefectures, take the candidates from `lookup`:

```js
if (autocomplete("004-0000")?.emptyReason === "multiple_cities") {
  [...new Set(lookup("004-0000").map(address => address.city))];
  // [ "札幌市厚別区", "札幌市清田区" ]
}
```

For several towns, `lookup` returns the original text, which is not always a list of names to choose from. It can contain ranges, and one entry can name several towns, such as 井道、奥井道、内井道 for `441-1324`. Show it as a hint and let the user type the town.

Undetermined fields are empty strings. Do not overwrite text the user has already typed with them. For some high-rise buildings, `town` includes the building name and floor, such as 中央アエル１階.

### Look up every entry

```js
const { lookup } = require("@kurashina-design/machi-postal");

// An ordinary address
lookup("100-0001");
// [ { prefecture: "東京都", city: "千代田区", town: "千代田", businessName: null, street: null } ]

// A postal code assigned to a business
lookup("060-8621");
// [ { prefecture: "北海道", city: "札幌市中央区", town: "北一条西",
//     businessName: "株式会社　日本経済新聞社　札幌支社", street: "６丁目１－２アーバンネット札幌ビル２Ｆ" } ]

// The original text can be a notice rather than a town name
lookup("060-0000");
// [ { prefecture: "北海道", city: "札幌市中央区", town: "以下に掲載がない場合", businessName: null, street: null } ]

// Unknown or malformed
lookup("000-0000");
// []
```

`businessName` and `street` are `null` for ordinary addresses. Several businesses can share a postal code, so check every entry.

### Python

```python
from machi_postal import autocomplete, lookup

address = autocomplete("060-0000")
if address is not None:
    print(address.prefecture, address.city)  # 北海道 札幌市中央区

print(lookup("060-8621")[0].business_name)  # 株式会社　日本経済新聞社　札幌支社
```

`lookup` returns `prefecture`, `city`, `town`, `business_name`, and `street`. `autocomplete` returns `prefecture`, `city`, `town`, and `empty_reason`, with the same strings as in Node.js. `business_name` and `street` are `None` for ordinary addresses, and `empty_reason` is `None` when every field is filled. Undetermined fields are empty strings.

### Java

```java
import jp.kurashina.machipostal.Postal;

Postal.autocomplete("060-0000").ifPresent(address ->
    System.out.println(address.prefecture() + " " + address.city())); // 北海道 札幌市中央区

System.out.println(Postal.lookup("060-8621").get(0).businessName()); // 株式会社　日本経済新聞社　札幌支社
```

`autocomplete` returns an `Optional`. `businessName()` and `street()` return `null` for ordinary addresses. `emptyReason()` returns a `Postal.EmptyReason`, such as `MULTIPLE_CITIES`, or `null`.

## Accepted input

| Input | Result |
|---|---|
| `1000001`, `100-0001` | Searched |
| Full-width `１００－０００１`, `〒100-0001`, surrounding spaces | Searched as the same code |
| Malformed text or an unknown code | No result |
| `null`, `undefined`, `None` | No result, like an empty field |
| Numbers and other non-strings | `TypeError` in Node.js and Python, because a number loses its leading zeros |

"No result" is an empty list from `lookup`, and `null`, `None`, or an empty `Optional` from `autocomplete`.

## Data

The data comes from the [address](https://www.post.japanpost.jp/service/search/zipcode/download/utf-zip.html) and [business](https://www.post.japanpost.jp/service/search/zipcode/download/office/index-zip.html) postal code files of Japan Post, which claims no copyright in them. See [NOTICE](https://github.com/kurashina-design/machi-postal/blob/main/NOTICE) for the sources and the processing. A GitHub Actions workflow checks for new data every month. An installed package never updates itself; new data arrives with a new version. The middle number of a version is the date Japan Post published the data: `1.20261130.0` contains the data of November 30, 2026.

The result is a starting point for input. It does not guarantee that an address exists or that mail can be delivered to it. machi-postal is not affiliated with or endorsed by Japan Post.

## Build from source

Run these in the repository root. Building the Java package needs JDK 9 or later and Maven.

```sh
mvn clean package            # Java: target/machi-postal-*.jar
npm pack                     # Node.js: a .tgz to install with npm
python3 -m pip install .     # Python
sh tests/check.sh            # test every postal code in all three languages
```

To rebuild the data, download the two ZIP files from the pages above and run `python3 update.py utf_ken_all.zip jigyosyo.zip`. The rules for town names are in [postal_rules.py](https://github.com/kurashina-design/machi-postal/blob/main/postal_rules.py).

Changes in each version are listed in [CHANGELOG.md](https://github.com/kurashina-design/machi-postal/blob/main/CHANGELOG.md).

## License

[MIT License](https://github.com/kurashina-design/machi-postal/blob/main/LICENSE). See the [Kurashina Design open source policy](https://github.com/kurashina-design/.github/blob/main/OPEN_SOURCE_POLICY.md) for the reasoning shared by all projects.
