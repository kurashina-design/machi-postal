import jp.kurashina.machipostal.Postal;

import java.io.InputStream;
import java.lang.reflect.Method;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

class Lookup {
    static String unescape(String text) {
        Matcher m = Pattern.compile("\\\\u([0-9a-f]{4})").matcher(text);
        StringBuffer result = new StringBuffer();
        while (m.find()) m.appendReplacement(result, String.valueOf((char) Integer.parseInt(m.group(1), 16)));
        return m.appendTail(result).toString();
    }

    static List<String> fields(Postal.Address a) {
        return Arrays.asList(a.prefecture(), a.city(), a.town(), a.businessName(), a.street());
    }

    // Closing one class loader must not break another that uses the same JAR.
    static void testClosedLoader() throws Exception {
        URL[] jar = {Postal.class.getProtectionDomain().getCodeSource().getLocation()};
        assert jar[0].getPath().endsWith(".jar") : jar[0];
        try (URLClassLoader loader = new URLClassLoader(jar, null)) {
            Method lookup = loader.loadClass(Postal.class.getName()).getMethod("lookup", String.class);
            assert lookup.invoke(null, "1000001").toString().equals(Postal.lookup("1000001").toString());
            try (URLClassLoader other = new URLClassLoader(jar, null);
                 InputStream stream = other.getResourceAsStream("machi_postal/data/100.tsv")) {
                assert stream.read() >= 0;
            }
            assert lookup.invoke(null, "0600000").toString().equals(Postal.lookup("0600000").toString());
        }
    }

    public static void main(String[] args) throws Exception {
        List<Postal.Address> chiyoda = Postal.lookup("100-0001");
        assert chiyoda.size() == 1;
        assert fields(chiyoda.get(0)).equals(Arrays.asList("東京都", "千代田区", "千代田", null, null));
        assert chiyoda.get(0).toString().equals(
                "Address[prefecture=東京都, city=千代田区, town=千代田, businessName=null, street=null]");
        Postal.Address office = Postal.lookup("060-8621").get(0);
        assert office.businessName().contains("日本経済新聞社");
        assert office.street().startsWith("６丁目");
        assert Postal.lookup("1008370").size() > 1;
        assert Postal.lookup("0040000").size() == 2;
        assert Postal.lookup("0000000").isEmpty();
        assert Postal.lookup(null).isEmpty() && !Postal.autocomplete(null).isPresent();

        testClosedLoader();

        // Value equality: separate calls create separate objects.
        Postal.Address again = Postal.lookup("1000001").get(0);
        assert again != chiyoda.get(0) && again.equals(chiyoda.get(0)) && again.hashCode() == chiyoda.get(0).hashCode();
        assert !again.equals(office) && !office.equals(again) && !again.equals(null);
        Postal.AutocompleteAddress first = Postal.autocomplete("1000001").get();
        Postal.AutocompleteAddress second = Postal.autocomplete("1000001").get();
        assert first.toString().equals(
                "AutocompleteAddress[prefecture=東京都, city=千代田区, town=千代田, emptyReason=null]");
        assert first != second && first.equals(second) && first.hashCode() == second.hashCode();
        assert !first.equals(Postal.autocomplete("0608621").get()) && !first.equals(again) && !again.equals(first);
        for (String code : new String[]{"1000001", "0000000", ""}) {
            try {
                Postal.lookup(code).add(office);
            } catch (UnsupportedOperationException expected) {
                continue;
            }
            throw new AssertionError("Mutable result: " + code);
        }

        List<String> inputs = Files.readAllLines(Paths.get("tests/inputs.tsv"));
        for (String line : inputs.subList(1, inputs.size())) {
            String[] row = line.split("\t", -1);
            String text = unescape(row[0]);
            boolean valid = !row[1].equals("-");
            assert Postal.lookup(text).equals(
                    valid ? Postal.lookup(row[1]) : Collections.<Postal.Address>emptyList()) : line;
            assert Postal.autocomplete(text).equals(
                    valid ? Postal.autocomplete(row[1]) : Optional.empty()) : line;
        }
        try (DirectoryStream<Path> paths = Files.newDirectoryStream(Paths.get("machi_postal/data"), "*.tsv")) {
            for (Path path : paths) {
                Map<String, List<List<String>>> expected = new HashMap<>();
                for (String line : Files.readAllLines(path)) {
                    String[] row = line.substring(8).split("\t", -1);
                    boolean business = row.length >= 5;
                    expected.computeIfAbsent(line.substring(0, 7), k -> new ArrayList<>()).add(Arrays.asList(
                            row[0], row[1], row[2], business ? row[3] : null, business ? row[4] : null));
                }
                expected.forEach((code, rows) -> {
                    List<List<String>> actual = new ArrayList<>();
                    for (Postal.Address a : Postal.lookup(code)) actual.add(fields(a));
                    assert actual.equals(rows) : code;
                });
            }
        }
        for (String line : Files.readAllLines(Paths.get(args[0]), StandardCharsets.UTF_8)) {
            String[] row = line.split("\t", -1);
            Optional<Postal.AutocompleteAddress> result = Postal.autocomplete(row[0]);
            assert result.isPresent() == !row[4].isEmpty() : row[0];
            result.ifPresent(a -> {
                assert Arrays.asList(a.prefecture(), a.city(), a.town())
                        .equals(Arrays.asList(row).subList(1, 4)) : row[0];
                String reason = a.emptyReason() == null ? "-" : a.emptyReason().name().toLowerCase(Locale.ROOT);
                assert reason.equals(row[4]) : row[0];
            });
        }
    }
}
