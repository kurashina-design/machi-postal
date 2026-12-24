import jp.kurashina.machipostal.Postal;

import java.nio.file.*;
import java.util.*;

class Lookup {
    public static void main(String[] args) throws Exception {
        assert Postal.lookup("100-0001").equals(java.util.List.of(
            new Postal.Address("東京都", "千代田区", "千代田")));
        var office = Postal.lookup("060-8621").get(0);
        assert office.businessName().contains("日本経済新聞社");
        assert office.street().startsWith("６丁目");
        assert Postal.lookup("1008370").size() > 1;
        assert Postal.lookup("0040000").size() == 2;
        assert Postal.lookup("0000000").isEmpty();
        assert Postal.lookup(null).isEmpty() && Postal.autocomplete(null).isEmpty();
        var escape = java.util.regex.Pattern.compile("\\\\u([0-9a-f]{4})");
        for (String line : Files.readAllLines(Path.of("tests/inputs.tsv")).stream().skip(1).toList()) {
            String[] row = line.split("\t", -1);
            String text = escape.matcher(row[0]).replaceAll(
                    m -> String.valueOf((char) Integer.parseInt(m.group(1), 16)));
            boolean valid = !row[1].equals("-");
            assert Postal.lookup(text).equals(valid ? Postal.lookup(row[1]) : List.of()) : line;
            assert Postal.autocomplete(text).equals(
                    valid ? Postal.autocomplete(row[1]) : Optional.empty()) : line;
        }
        try (var paths = Files.newDirectoryStream(Path.of("machi_postal/data"), "*.tsv")) {
            for (var path : paths) {
                var expected = new HashMap<String, List<String>>();
                for (String line : Files.readAllLines(path)) {
                    String[] fields = line.substring(8).split("\t", -1);
                    String raw = String.join("\t", Arrays.copyOf(fields, fields.length >= 5 ? 5 : 3));
                    expected.computeIfAbsent(line.substring(0, 7), k -> new ArrayList<>())
                            .add(raw);
                }
                expected.forEach((code, rows) -> {
                    var actual = Postal.lookup(code).stream().map(a -> {
                        String base = String.join("\t", a.prefecture(), a.city(), a.town());
                        return a.businessName() == null ? base : base + "\t" + a.businessName() + "\t" + a.street();
                    }).toList();
                    assert actual.equals(rows) : code;
                });
            }
        }
        try (var lines = Files.lines(Path.of(args[0]))) {
            lines.forEach(line -> {
                String[] row = line.split("\t", -1);
                var result = Postal.autocomplete(row[0]);
                if (row[1].isEmpty()) {
                    assert result.isEmpty() : row[0];
                } else {
                    assert result.orElseThrow().equals(
                            new Postal.AutocompleteAddress(row[1], row[2], row[3])) : row[0];
                }
            });
        }
    }
}
