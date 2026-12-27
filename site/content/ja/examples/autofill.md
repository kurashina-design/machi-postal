---
title: "入力を消さない補完"
description: "住所フォームを補完し、利用者が入力した内容は残します。"
demo: autofill
category: forms
order: 1
uses: [autocomplete]
---

## しくみ

`autocomplete` は、郵便番号だけでは決まらない項目を空文字にします。それをそのままフォームに書くと、利用者が入力した町域まで消えてしまいます。

そこで、前回の検索で補完した内容を覚えておきます。書き換えるのは、新しい値があるときか、前回補完した値のままのときだけです。下の例では、2回目の検索で前の町域を消し、3回目では入力された町域を残しています。

## 各言語で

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

出力:

```text
prefecture="東京都" city="千代田区" town="千代田"
prefecture="秋田県" city="秋田市" town=""
prefecture="秋田県" city="秋田市" town="土崎港古川町"
```
