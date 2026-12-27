package jp.kurashina.machipostal;

import java.io.*;
import java.net.JarURLConnection;
import java.net.URL;
import java.net.URLConnection;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;

/** Offline lookup of Japanese postal codes. All methods are thread-safe. */
public final class Postal {
    private static final String SPACES = "\t\n\r \u00a0\u3000";
    private static final String HYPHENS = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u30fc\uff0d\uff70";

    private Postal() {}

    /** Why the first empty field of an {@link AutocompleteAddress} is empty. */
    public enum EmptyReason {
        /** The entries are in different prefectures. {@link #lookup} returns the candidates. */
        MULTIPLE_PREFECTURES,
        /** The entries are in different cities, wards, towns, or villages. {@link #lookup} returns the candidates. */
        MULTIPLE_CITIES,
        /** The entries have different town names. {@link #lookup} returns the candidates. */
        MULTIPLE_TOWNS,
        /** The Japan Post data names no town for the postal code. */
        NO_TOWN
    }

    /** The part of an address shared by every entry of a postal code. Undetermined fields are empty. */
    public static final class AutocompleteAddress {
        private final String prefecture;
        private final String city;
        private final String town;
        private final EmptyReason emptyReason;

        AutocompleteAddress(String prefecture, String city, String town, EmptyReason emptyReason) {
            this.prefecture = prefecture;
            this.city = city;
            this.town = town;
            this.emptyReason = emptyReason;
        }

        /**
         * Returns the prefecture, or an empty string.
         *
         * @return the prefecture, or an empty string
         */
        public String prefecture() {
            return prefecture;
        }

        /**
         * Returns the city, ward, town, or village, or an empty string.
         *
         * @return the city, ward, town, or village, or an empty string
         */
        public String city() {
            return city;
        }

        /**
         * Returns the town name, or an empty string; for some high-rise buildings it includes the building name and floor.
         *
         * @return the town name, or an empty string; for some high-rise buildings it includes the building name and floor
         */
        public String town() {
            return town;
        }

        /**
         * Returns why a field is empty, or null if every field is filled.
         *
         * @return why a field is empty, or null if every field is filled
         */
        public EmptyReason emptyReason() {
            return emptyReason;
        }

        @Override
        public boolean equals(Object other) {
            if (!(other instanceof AutocompleteAddress)) return false;
            AutocompleteAddress that = (AutocompleteAddress) other;
            return prefecture.equals(that.prefecture) && city.equals(that.city) && town.equals(that.town)
                    && emptyReason == that.emptyReason;
        }

        @Override
        public int hashCode() {
            return Objects.hash(prefecture, city, town, emptyReason);
        }

        @Override
        public String toString() {
            return "AutocompleteAddress[prefecture=" + prefecture + ", city=" + city + ", town=" + town
                    + ", emptyReason=" + emptyReason + "]";
        }
    }

    /** One entry of the Japan Post data, as published. */
    public static final class Address {
        private final String prefecture;
        private final String city;
        private final String town;
        private final String businessName;
        private final String street;

        Address(String prefecture, String city, String town, String businessName, String street) {
            this.prefecture = prefecture;
            this.city = city;
            this.town = town;
            this.businessName = businessName;
            this.street = street;
        }

        /**
         * Returns the prefecture.
         *
         * @return the prefecture
         */
        public String prefecture() {
            return prefecture;
        }

        /**
         * Returns the city, ward, town, or village.
         *
         * @return the city, ward, town, or village
         */
        public String city() {
            return city;
        }

        /**
         * Returns the original town text, which can be a notice such as 以下に掲載がない場合.
         *
         * @return the original town text, which can be a notice such as 以下に掲載がない場合
         */
        public String town() {
            return town;
        }

        /**
         * Returns the business name, or null for an ordinary address.
         *
         * @return the business name, or null for an ordinary address
         */
        public String businessName() {
            return businessName;
        }

        /**
         * Returns the street and building of a business (may be empty), or null for an ordinary address.
         *
         * @return the street and building of a business (may be empty), or null for an ordinary address
         */
        public String street() {
            return street;
        }

        @Override
        public boolean equals(Object other) {
            if (!(other instanceof Address)) return false;
            Address that = (Address) other;
            return prefecture.equals(that.prefecture) && city.equals(that.city) && town.equals(that.town)
                    && Objects.equals(businessName, that.businessName) && Objects.equals(street, that.street);
        }

        @Override
        public int hashCode() {
            return Objects.hash(prefecture, city, town, businessName, street);
        }

        @Override
        public String toString() {
            return "Address[prefecture=" + prefecture + ", city=" + city + ", town=" + town
                    + ", businessName=" + businessName + ", street=" + street + "]";
        }
    }

    private static final Map<String, byte[]> CACHE = new LinkedHashMap<String, byte[]>(16, 0.75f, true) {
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
                URL resource = Postal.class.getResource("/".concat(entryName));
                if (resource == null) return new byte[0];
                URLConnection connection = resource.openConnection();
                JarURLConnection jar = connection instanceof JarURLConnection
                        ? (JarURLConnection) connection : null;
                if (jar != null && jar.getUseCaches()
                        && "file".equals(jar.getJarFileURL().getProtocol())
                        && entryName.equals(jar.getEntryName())) {
                    dataJar = jar.getJarFile();
                } else {
                    try (InputStream stream = connection.getInputStream()) {
                        return readAll(stream);
                    }
                }
            }
            JarEntry entry = dataJar.getJarEntry(entryName);
            if (entry == null) return new byte[0];
            try (DataInputStream stream = new DataInputStream(dataJar.getInputStream(entry))) {
                byte[] data = new byte[Math.toIntExact(entry.getSize())];
                stream.readFully(data);
                return data;
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static byte[] readAll(InputStream stream) throws IOException {
        ByteArrayOutputStream result = new ByteArrayOutputStream();
        byte[] buffer = new byte[8192];
        int count;
        while ((count = stream.read(buffer)) >= 0) result.write(buffer, 0, count);
        return result.toByteArray();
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

    private static Optional<AutocompleteAddress> completed(
            String prefecture, String city, String town, EmptyReason emptyReason) {
        return Optional.of(new AutocompleteAddress(prefecture, city, town, emptyReason));
    }

    /**
     * Returns the address to fill into a form. Accepts the same input as {@link #lookup}.
     *
     * @param code postal code
     * @return the shared part, or empty if the code is null, malformed, or unknown
     */
    public static Optional<AutocompleteAddress> autocomplete(String code) {
        String key = normalize(code);
        if (key == null) return Optional.empty();
        byte[] data = partition(key.substring(0, 3));
        int pos = lowerBound(data, key);
        if (pos >= data.length || compare(data, pos, key) != 0) return Optional.empty();
        String[] row = fields(data, pos, lineEnd(data, pos));
        if (row.length == 4 || row.length == 6) {
            String tag = row[row.length - 1];
            if (tag.equals("0")) return completed("", "", "", EmptyReason.MULTIPLE_PREFECTURES);
            if (tag.equals("1")) return completed(row[0], "", "", EmptyReason.MULTIPLE_CITIES);
            if (tag.equals("4")) return completed(row[0], row[1], "", EmptyReason.MULTIPLE_TOWNS);
            row[2] = tag.substring(1);
        }
        return completed(row[0], row[1], row[2], row[2].isEmpty() ? EmptyReason.NO_TOWN : null);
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
        if (key == null) return Collections.emptyList();
        byte[] data = partition(key.substring(0, 3));
        List<Address> results = new ArrayList<>();
        int pos = lowerBound(data, key);
        while (pos < data.length && compare(data, pos, key) == 0) {
            int end = lineEnd(data, pos);
            String[] fields = fields(data, pos, end);
            results.add(fields.length < 5 ? new Address(fields[0], fields[1], fields[2], null, null)
                    : new Address(fields[0], fields[1], fields[2], fields[3], fields[4]));
            pos = end + 1;
        }
        return Collections.unmodifiableList(results);
    }
}
