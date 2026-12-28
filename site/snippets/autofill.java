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
