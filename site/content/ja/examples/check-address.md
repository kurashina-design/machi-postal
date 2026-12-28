---
title: "保存済みの住所を確かめる"
description: "郵便番号と、都道府県・市区町村が食い違う行を見つけます。"
demo: check-address
category: data
order: 2
uses: [lookup]
---

## しくみ

1つの郵便番号が複数の市区町村にまたがることがあるので、どれか1件と一致すれば正しいとみなします。不一致は確認が要る行という意味で、誤りとは限りません。保存した後に、市町村合併や名称の変更があったのかもしれません。

## 各言語で

::code-group

```js [Node.js]
import { lookup } from "@kurashina-design/machi-postal";

// Stored rows: the postal code, prefecture, and city.
const rows = [
  ["100-0001", "東京都", "千代田区"],
  ["060-0000", "北海道", "札幌市北区"],
  ["498-0000", "愛知県", "弥富市"],
  ["000-0000", "東京都", "港区"],
];

for (const [code, prefecture, city] of rows) {
  const entries = lookup(code);
  // A code can cover several cities, so one matching entry is enough.
  const matches = entries.some((entry) => entry.prefecture === prefecture && entry.city === city);
  const status = matches ? "ok" : entries.length ? "mismatch" : "unknown code";
  console.log([code, prefecture, city, status].join(","));
}
```

```python [Python]
from machi_postal import lookup

# Stored rows: the postal code, prefecture, and city.
rows = [
    ("100-0001", "東京都", "千代田区"),
    ("060-0000", "北海道", "札幌市北区"),
    ("498-0000", "愛知県", "弥富市"),
    ("000-0000", "東京都", "港区"),
]

for code, prefecture, city in rows:
    entries = lookup(code)
    # A code can cover several cities, so one matching entry is enough.
    matches = any((entry.prefecture, entry.city) == (prefecture, city) for entry in entries)
    status = "ok" if matches else "mismatch" if entries else "unknown code"
    print(",".join([code, prefecture, city, status]))
```

```java [Java]
import java.util.List;
import jp.kurashina.machipostal.Postal;

// Stored rows: the postal code, prefecture, and city.
String[][] rows = {
    {"100-0001", "東京都", "千代田区"},
    {"060-0000", "北海道", "札幌市北区"},
    {"498-0000", "愛知県", "弥富市"},
    {"000-0000", "東京都", "港区"},
};

for (String[] row : rows) {
  List<Postal.Address> entries = Postal.lookup(row[0]);
  // A code can cover several cities, so one matching entry is enough.
  boolean matches = entries.stream()
      .anyMatch(entry -> entry.prefecture().equals(row[1]) && entry.city().equals(row[2]));
  String status = matches ? "ok" : entries.isEmpty() ? "unknown code" : "mismatch";
  System.out.println(String.join(",", row) + "," + status);
}
```

::

出力:

```text
100-0001,東京都,千代田区,ok
060-0000,北海道,札幌市北区,mismatch
498-0000,愛知県,弥富市,ok
000-0000,東京都,港区,unknown code
```
