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
