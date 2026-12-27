---
title: "Add addresses to a CSV"
description: "Add the prefecture, city, and town to a list of postal codes."
demo: fill-csv
category: data
order: 3
uses: [autocomplete, emptyReason]
---

## How it works

Every row keeps its original postal code. The last column says which rows need a person: it holds the reason a field is empty, or `not_found`.

Read the column as text. As a number, a postal code that starts with zero loses it.

## In each language

::code-group

```js [Node.js]
import { autocomplete } from "@kurashina-design/machi-postal";

// Read the postal codes as text: as numbers they would lose their leading zeros.
const rows = [["1", "1000001"], ["2", "０６０－０８１０"], ["3", "011-0951"], ["4", "0000000"]];

console.log("id,postal_code,prefecture,city,town,note");
for (const [id, code] of rows) {
  const address = autocomplete(code);
  const { prefecture = "", city = "", town = "" } = address ?? {};
  console.log([id, code, prefecture, city, town, address ? address.emptyReason ?? "" : "not_found"].join(","));
}
```

```python [Python]
from machi_postal import autocomplete

# Read the postal codes as text: as numbers they would lose their leading zeros.
rows = [("1", "1000001"), ("2", "０６０－０８１０"), ("3", "011-0951"), ("4", "0000000")]

print("id,postal_code,prefecture,city,town,note")
for row_id, code in rows:
    address = autocomplete(code)
    values = address if address else ("", "", "", "not_found")
    print(",".join([row_id, code, *(value or "" for value in values)]))
```

```java [Java]
import java.util.Locale;
import jp.kurashina.machipostal.Postal;

// Read the postal codes as text: as numbers they would lose their leading zeros.
String[][] rows = {{"1", "1000001"}, {"2", "０６０－０８１０"}, {"3", "011-0951"}, {"4", "0000000"}};

System.out.println("id,postal_code,prefecture,city,town,note");
for (String[] row : rows) {
  String values = Postal.autocomplete(row[1])
      .map(a -> String.join(",", a.prefecture(), a.city(), a.town(),
          a.emptyReason() == null ? "" : a.emptyReason().name().toLowerCase(Locale.ROOT)))
      .orElse(",,,not_found");
  System.out.println(row[0] + "," + row[1] + "," + values);
}
```

::

Output:

```text
id,postal_code,prefecture,city,town,note
1,1000001,東京都,千代田区,千代田,
2,０６０－０８１０,北海道,札幌市北区,北十条西,
3,011-0951,秋田県,秋田市,,multiple_towns
4,0000000,,,,not_found
```
