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
