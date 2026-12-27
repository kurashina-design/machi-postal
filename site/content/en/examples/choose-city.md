---
title: "Choose a city"
description: "Offer the candidates when one postal code covers several cities or prefectures."
demo: choose-city
category: forms
order: 2
uses: [autocomplete, lookup]
---

## How it works

`emptyReason` tells when there is something to choose. The candidates come from `lookup`, with duplicates removed.

This is not needed often, so most users never see the choice.

## In each language

::code-group

```js [Node.js]
import { autocomplete, lookup } from "@kurashina-design/machi-postal";

for (const code of ["100-0001", "004-0000", "498-0000"]) {
  const reason = autocomplete(code)?.emptyReason;
  if (reason === "multiple_cities" || reason === "multiple_prefectures") {
    // Several entries can name the same city, so remove duplicates.
    const options = new Set(lookup(code).map((entry) => `${entry.prefecture} ${entry.city}`));
    console.log(`${code}: choose from ${[...options].join(" / ")}`);
  } else {
    console.log(`${code}: nothing to choose`);
  }
}
```

```python [Python]
from machi_postal import autocomplete, lookup

for code in ["100-0001", "004-0000", "498-0000"]:
    address = autocomplete(code)
    if address and address.empty_reason in ("multiple_cities", "multiple_prefectures"):
        # Several entries can name the same city, so remove duplicates.
        options = dict.fromkeys(f"{entry.prefecture} {entry.city}" for entry in lookup(code))
        print(f"{code}: choose from {' / '.join(options)}")
    else:
        print(f"{code}: nothing to choose")
```

```java [Java]
import java.util.stream.Collectors;
import jp.kurashina.machipostal.Postal;

for (String code : new String[] {"100-0001", "004-0000", "498-0000"}) {
  Postal.EmptyReason reason = Postal.autocomplete(code).map(address -> address.emptyReason()).orElse(null);
  if (reason == Postal.EmptyReason.MULTIPLE_CITIES || reason == Postal.EmptyReason.MULTIPLE_PREFECTURES) {
    // Several entries can name the same city, so remove duplicates.
    String options = Postal.lookup(code).stream()
        .map(entry -> entry.prefecture() + " " + entry.city()).distinct().collect(Collectors.joining(" / "));
    System.out.println(code + ": choose from " + options);
  } else {
    System.out.println(code + ": nothing to choose");
  }
}
```

::

Output:

```text
100-0001: nothing to choose
004-0000: choose from 北海道 札幌市厚別区 / 北海道 札幌市清田区
498-0000: choose from 三重県 桑名郡木曽岬町 / 愛知県 弥富市
```
