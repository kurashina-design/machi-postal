---
title: "Find the business"
description: "Get the name and address of a business from its own postal code."
demo: business
category: data
order: 1
uses: [lookup, businessName, street]
---

## How it works

Japan Post assigns postal codes to individual businesses that receive a lot of mail. For these, `lookup` also returns the name and the street. For ordinary addresses both are `null`.

Several businesses can share one code, so handle every entry. The example prints the number of businesses and the first three.

## In each language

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

Output:

```text
060-8621: 1
  株式会社　日本経済新聞社　札幌支社 | 北海道札幌市中央区北一条西６丁目１－２アーバンネット札幌ビル２Ｆ
100-8370: 10
  古河キャステック　株式会社　東京支店 | 東京都千代田区大手町２丁目６番４号
  古河ビジネスサービス　株式会社 | 東京都千代田区大手町２丁目６番４号
  古河メタルリソース　株式会社 | 東京都千代田区大手町２丁目６番４号
100-0001: 0
```
