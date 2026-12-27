---
title: "Fill in without erasing"
description: "Fill in an address form, and keep what the user has typed."
demo: autofill
category: forms
order: 1
uses: [autocomplete]
---

## How it works

`autocomplete` leaves a field empty when the postal code does not settle it. Writing that empty string into the form would erase a town the user has already typed.

The form therefore remembers what the last search filled in. A field is replaced when there is a new value, or when it still holds the old one. In the second search below the old town is cleared, and in the third the typed town stays.

## In each language

::code-group

```js [Node.js]
import { autocomplete } from "@kurashina-design/machi-postal";

const form = { prefecture: "", city: "", town: "" };
let filled = { ...form };

// An empty result clears only what the last search filled in, never what the user typed.
function fill(code) {
  const address = autocomplete(code);
  if (!address) return;
  for (const name of Object.keys(form)) {
    if (address[name] || form[name] === filled[name]) form[name] = address[name];
  }
  filled = address;
}
const show = () => console.log(Object.entries(form).map(([name, value]) => `${name}="${value}"`).join(" "));

fill("100-0001");
show();
fill("011-0951"); // several towns
show();
form.town = "土崎港古川町"; // typed by the user
fill("０１１－０９５１"); // the same code, typed again
show();
```

```python [Python]
from machi_postal import autocomplete

form = {"prefecture": "", "city": "", "town": ""}
filled = dict(form)


# An empty result clears only what the last search filled in, never what the user typed.
def fill(code):
    address = autocomplete(code)
    if address is None:
        return
    for name in form:
        value = getattr(address, name)
        if value or form[name] == filled[name]:
            form[name] = value
        filled[name] = value


def show():
    print(" ".join(f'{name}="{value}"' for name, value in form.items()))


fill("100-0001")
show()
fill("011-0951")  # several towns
show()
form["town"] = "土崎港古川町"  # typed by the user
fill("０１１－０９５１")  # the same code, typed again
show()
```

```java [Java]
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.StringJoiner;
import java.util.function.Consumer;
import jp.kurashina.machipostal.Postal;

Map<String, String> form = new LinkedHashMap<>();
for (String name : new String[] {"prefecture", "city", "town"}) form.put(name, "");
Map<String, String> filled = new LinkedHashMap<>(form);

// An empty result clears only what the last search filled in, never what the user typed.
Consumer<String> fill = code -> Postal.autocomplete(code).ifPresent(address -> {
  Map<String, String> result = new LinkedHashMap<>();
  result.put("prefecture", address.prefecture());
  result.put("city", address.city());
  result.put("town", address.town());
  result.forEach((name, value) -> {
    if (!value.isEmpty() || form.get(name).equals(filled.get(name))) form.put(name, value);
    filled.put(name, value);
  });
});
Runnable show = () -> {
  StringJoiner line = new StringJoiner(" ");
  form.forEach((name, value) -> line.add(name + "=\"" + value + "\""));
  System.out.println(line);
};

fill.accept("100-0001");
show.run();
fill.accept("011-0951"); // several towns
show.run();
form.put("town", "土崎港古川町"); // typed by the user
fill.accept("０１１－０９５１"); // the same code, typed again
show.run();
```

::

Output:

```text
prefecture="東京都" city="千代田区" town="千代田"
prefecture="秋田県" city="秋田市" town=""
prefecture="秋田県" city="秋田市" town="土崎港古川町"
```
