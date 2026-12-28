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
