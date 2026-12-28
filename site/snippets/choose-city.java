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
