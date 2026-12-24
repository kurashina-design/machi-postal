package jp.kurashina.machipostal;

import java.io.*;
import java.net.JarURLConnection;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.jar.JarFile;

public final class Postal {
    private Postal() {}

    public record AutocompleteAddress(String prefecture, String city, String town) {}

    public record Address(String prefecture, String city, String town,
                          String businessName, String street) {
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

    private static boolean isValid(String code) {
        if (code == null || (code.length() != 7 && code.length() != 8)) return false;
        for (int i = 0; i < code.length(); i++) {
            char ch = code.charAt(i);
            if (i == 3 && code.length() == 8) {
                if (ch != '-') return false;
            } else if (ch < '0' || ch > '9') {
                return false;
            }
        }
        return true;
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

    public static Optional<AutocompleteAddress> autocomplete(String code) {
        if (!isValid(code)) return Optional.empty();
        byte[] data = partition(code.substring(0, 3));
        String key = code.replace("-", "");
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

    public static List<Address> lookup(String code) {
        if (!isValid(code)) return List.of();
        byte[] data = partition(code.substring(0, 3));
        String key = code.replace("-", "");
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
