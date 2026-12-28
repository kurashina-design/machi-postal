---
title: "事業所を調べる"
description: "事業所の個別郵便番号から、事業所名と所在地を取り出します。"
demo: business
category: data
order: 1
uses: [lookup, businessName, street]
---

## しくみ

郵便物の多い事業所には、個別の郵便番号が割り当てられています。その番号では、`lookup` が事業所名と番地も返します。一般の住所では、どちらも `null` です。

1つの番号を複数の事業所が共有することがあるので、全件を扱ってください。例では、件数と最初の3件を出力しています。

## 各言語で

::code-group

```js [Node.js]
import { lookup } from "@kurashina-design/machi-postal";

for (const code of ["060-8621", "100-8370", "100-0001"]) {
  const businesses = lookup(code).filter((entry) => entry.businessName !== null);
  console.log(`${code}: ${businesses.length}`);
  for (const { businessName, prefecture, city, town, street } of businesses.slice(0, 3)) {
    console.log(`  ${businessName} | ${prefecture}${city}${town}${street}`);
  }
}
```

```python [Python]
from machi_postal import lookup

for code in ["060-8621", "100-8370", "100-0001"]:
    businesses = [entry for entry in lookup(code) if entry.business_name is not None]
    print(f"{code}: {len(businesses)}")
    for entry in businesses[:3]:
        print(f"  {entry.business_name} | {entry.prefecture}{entry.city}{entry.town}{entry.street}")
```

```java [Java]
import java.util.List;
import java.util.stream.Collectors;
import jp.kurashina.machipostal.Postal;

for (String code : new String[] {"060-8621", "100-8370", "100-0001"}) {
  List<Postal.Address> businesses = Postal.lookup(code).stream()
      .filter(entry -> entry.businessName() != null).collect(Collectors.toList());
  System.out.println(code + ": " + businesses.size());
  businesses.stream().limit(3).forEach(entry -> System.out.println("  " + entry.businessName() + " | "
      + entry.prefecture() + entry.city() + entry.town() + entry.street()));
}
```

::

出力:

```text
060-8621: 1
  株式会社　日本経済新聞社　札幌支社 | 北海道札幌市中央区北一条西６丁目１－２アーバンネット札幌ビル２Ｆ
100-8370: 10
  古河キャステック　株式会社　東京支店 | 東京都千代田区大手町２丁目６番４号
  古河ビジネスサービス　株式会社 | 東京都千代田区大手町２丁目６番４号
  古河メタルリソース　株式会社 | 東京都千代田区大手町２丁目６番４号
100-0001: 0
```
