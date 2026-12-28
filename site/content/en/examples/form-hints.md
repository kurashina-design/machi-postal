---
title: "Show the right hint"
description: "Tell the user what to enter next, based on why a field is empty."
demo: form-hints
category: forms
order: 3
uses: [autocomplete, lookup, emptyReason]
---

## How it works

Each value of `emptyReason` calls for a different hint. For several towns, the original text from `lookup` helps the user, but it is not a list to choose from: `441-1324` names three towns in one entry.

[Why a field is empty](/docs/empty-reason) explains every value.

## In each language

::code-group

```js [Node.js]
import { autocomplete, lookup } from "@kurashina-design/machi-postal";

const hints = {
  no_town: "Enter the town, if there is one.",
  multiple_towns: "Enter the town.",
  multiple_cities: "Choose the city.",
  multiple_prefectures: "Choose the prefecture and city.",
};

for (const code of ["170-0014", "060-0000", "441-1324", "004-0000", "498-0000", "000-0000"]) {
  const address = autocomplete(code);
  let hint = address ? hints[address.emptyReason] ?? "Enter the rest of the address." : "Check the postal code.";
  // The original text is a hint to read, not a list to choose from.
  if (address?.emptyReason === "multiple_towns") {
    hint += ` (${lookup(code).map((entry) => entry.town).join(" / ")})`;
  }
  console.log(`${code}: ${hint}`);
}
```

```python [Python]
from machi_postal import autocomplete, lookup

hints = {
    None: "Enter the rest of the address.",
    "no_town": "Enter the town, if there is one.",
    "multiple_towns": "Enter the town.",
    "multiple_cities": "Choose the city.",
    "multiple_prefectures": "Choose the prefecture and city.",
}

for code in ["170-0014", "060-0000", "441-1324", "004-0000", "498-0000", "000-0000"]:
    address = autocomplete(code)
    hint = hints[address.empty_reason] if address else "Check the postal code."
    # The original text is a hint to read, not a list to choose from.
    if address and address.empty_reason == "multiple_towns":
        hint += f" ({' / '.join(entry.town for entry in lookup(code))})"
    print(f"{code}: {hint}")
```

```java [Java]
import java.util.EnumMap;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;
import jp.kurashina.machipostal.Postal;

Map<Postal.EmptyReason, String> hints = new EnumMap<>(Postal.EmptyReason.class);
hints.put(Postal.EmptyReason.NO_TOWN, "Enter the town, if there is one.");
hints.put(Postal.EmptyReason.MULTIPLE_TOWNS, "Enter the town.");
hints.put(Postal.EmptyReason.MULTIPLE_CITIES, "Choose the city.");
hints.put(Postal.EmptyReason.MULTIPLE_PREFECTURES, "Choose the prefecture and city.");

for (String code : new String[] {"170-0014", "060-0000", "441-1324", "004-0000", "498-0000", "000-0000"}) {
  Optional<Postal.AutocompleteAddress> address = Postal.autocomplete(code);
  Postal.EmptyReason reason = address.map(a -> a.emptyReason()).orElse(null);
  String hint = !address.isPresent() ? "Check the postal code."
      : reason == null ? "Enter the rest of the address." : hints.get(reason);
  // The original text is a hint to read, not a list to choose from.
  if (reason == Postal.EmptyReason.MULTIPLE_TOWNS) {
    hint += " (" + Postal.lookup(code).stream().map(e -> e.town()).collect(Collectors.joining(" / ")) + ")";
  }
  System.out.println(code + ": " + hint);
}
```

::

Output:

```text
170-0014: Enter the rest of the address.
060-0000: Enter the town, if there is one.
441-1324: Enter the town. (井道、奥井道、内井道)
004-0000: Choose the city.
498-0000: Choose the prefecture and city.
000-0000: Check the postal code.
```
