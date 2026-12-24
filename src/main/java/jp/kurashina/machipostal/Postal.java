package jp.kurashina.machipostal;

import java.io.*;
import java.net.JarURLConnection;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.jar.JarFile;

/** Offline lookup of Japanese postal codes. All methods are thread-safe. */
public final class Postal {
    private static final String SPACES = "\t\n\r \u00a0\u3000";
    private static final String HYPHENS = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u30fc\uff0d\uff70";

    private Postal() {}

    /**
     * The part of an address shared by every entry of a postal code. Undetermined fields are empty.
     *
     * @param prefecture prefecture
     * @param city city, ward, town, or village
     * @param town town name; for some high-rise buildings it includes the building name and floor
     */
    public record AutocompleteAddress(String prefecture, String city, String town) {}

    /**
     * One entry of the Japan Post data, as published.
     *
     * @param prefecture prefecture
     * @param city city, ward, town, or village
     * @param town original text, which can be a notice such as 以下に掲載がない場合
     * @param businessName business name, or null for an ordinary address
     * @param street street and building of a business (may be empty), or null for an ordinary address
     */
    public record Address(String prefecture, String city, String town,
                          String businessName, String street) {
        /**
         * Creates an ordinary address, without a business.
         *
         * @param prefecture prefecture
         * @param city city, ward, town, or village
         * @param town town name
         */
        public Address(String prefecture, String city, String town) {
            this(prefecture, city, town, null, null);
        }
    }

    private static final Map<String, byte[]> CACHE = new LinkedHashMap<>(16, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<String, byte[]> entry) {
            return size() > 16;
        }
    };

    // Accessed under the CACHE lock. Only reuse a JDK-managed local JAR.
    private static JarFile dataJar;

    private static byte[] load(String prefix) {
        String entryName = "machi_postal/data/".concat(prefix).concat(".tsv");
        try {
            if (dataJar == null) {
                var resource = Postal.class.getResource("/".concat(entryName));
                if (resource == null) return new byte[0];
                var connection = resource.openConnection();
                if (connection instanceof JarURLConnection jar && jar.getUseCaches()
                        && "file".equals(jar.getJarFileURL().getProtocol())
                        && entryName.equals(jar.getEntryName())) {
                    dataJar = jar.getJarFile();
                } else {
                    try (var stream = connection.getInputStream()) {
                        return stream.readAllBytes();
                    }
                }
            }
            var entry = dataJar.getJarEntry(entryName);
            if (entry == null) return new byte[0];
            try (var stream = dataJar.getInputStream(entry)) {
                byte[] data = new byte[Math.toIntExact(entry.getSize())];
                if (stream.readNBytes(data, 0, data.length) != data.length) {
                    throw new EOFException(entryName);
                }
                return data;
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static int compare(byte[] data, int start, String code) {
        for (int i = 0; i < 7; i++) {
            int diff = data[start + i] - code.charAt(i);
            if (diff != 0) return diff;
        }
        return 0;
    }

    private static int lineEnd(byte[] data, int pos) {
        while (pos < data.length && data[pos] != '\n') pos++;
        return pos;
    }

    // Both bounds are row starts or EOF. Find the first row with code >= key.
    private static int lowerBound(byte[] data, String key) {
        int low = 0, high = data.length;
        while (low < high) {
            int start = (low + high) >>> 1;
            while (start > low && data[start - 1] != '\n') start--;
            if (compare(data, start, key) < 0) low = lineEnd(data, start) + 1;
            else high = start;
        }
        return low;
    }

    private static boolean isSpace(char ch) {
        return SPACES.indexOf(ch) >= 0;
    }

    // Returns seven ASCII digits, or null. Keep the rules in sync with the other languages.
    private static String normalize(String code) {
        if (code == null) return null;
        int start = 0, end = code.length();
        while (start < end && isSpace(code.charAt(start))) start++;
        while (end > start && isSpace(code.charAt(end - 1))) end--;
        if (start < end && code.charAt(start) == '\u3012') {
            start++;
            while (start < end && isSpace(code.charAt(start))) start++;
        }
        int length = end - start;
        if (length != 7 && (length != 8 || HYPHENS.indexOf(code.charAt(start + 3)) < 0)) return null;
        char[] digits = new char[7];
        for (int i = 0; i < 7; i++) {
            char ch = code.charAt(start + (length == 8 && i >= 3 ? i + 1 : i));
            if (ch >= '\uff10' && ch <= '\uff19') ch -= '\uff10' - '0';
            if (ch < '0' || ch > '9') return null;
            digits[i] = ch;
        }
        return new String(digits);
    }

    private static byte[] partition(String prefix) {
        byte[] data;
        synchronized (CACHE) {
            data = CACHE.get(prefix);
            if (data == null) {
                data = load(prefix);
                CACHE.put(prefix, data);
            }
        }
        return data;
    }

    private static String[] fields(byte[] data, int pos, int end) {
        int limit = data[end - 1] == '\r' ? end - 1 : end;
        return new String(data, pos + 8, limit - pos - 8, StandardCharsets.UTF_8).split("\t", -1);
    }

    /**
     * Returns the address to fill into a form. Accepts the same input as {@link #lookup}.
     *
     * @param code postal code
     * @return the shared part, or empty if not even the prefecture can be determined
     */
    public static Optional<AutocompleteAddress> autocomplete(String code) {
        String key = normalize(code);
        if (key == null) return Optional.empty();
        byte[] data = partition(key.substring(0, 3));
        int pos = lowerBound(data, key);
        if (pos >= data.length || compare(data, pos, key) != 0) return Optional.empty();
        var row = fields(data, pos, lineEnd(data, pos));
        if (row.length == 4 || row.length == 6) {
            String tag = row[row.length - 1];
            if (tag.equals("0")) return Optional.empty();
            if (tag.equals("1")) row[1] = "";
            row[2] = tag.substring(1);
        }
        return Optional.of(new AutocompleteAddress(row[0], row[1], row[2]));
    }

    /**
     * Returns every entry for a postal code.
     *
     * <p>Accepts seven digits with an optional hyphen after the third. Full-width
     * characters, a leading postal mark (〒), and surrounding spaces are also accepted.
     *
     * @param code postal code
     * @return an unmodifiable list, empty if the code is null, malformed, or unknown
     */
    public static List<Address> lookup(String code) {
        String key = normalize(code);
        if (key == null) return List.of();
        byte[] data = partition(key.substring(0, 3));
        var results = new ArrayList<Address>();
        int pos = lowerBound(data, key);
        while (pos < data.length && compare(data, pos, key) == 0) {
            int end = lineEnd(data, pos);
            var fields = fields(data, pos, end);
            results.add(fields.length < 5 ? new Address(fields[0], fields[1], fields[2])
                    : new Address(fields[0], fields[1], fields[2], fields[3], fields[4]));
            pos = end + 1;
        }
        return List.copyOf(results);
    }
}
