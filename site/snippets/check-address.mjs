import { lookup } from "@kurashina-design/machi-postal";

// Stored rows: the postal code, prefecture, and city.
const rows = [
  ["100-0001", "東京都", "千代田区"],
  ["060-0000", "北海道", "札幌市北区"],
  ["498-0000", "愛知県", "弥富市"],
  ["000-0000", "東京都", "港区"],
];

for (const [code, prefecture, city] of rows) {
  const entries = lookup(code);
  // A code can cover several cities, so one matching entry is enough.
  const matches = entries.some((entry) => entry.prefecture === prefecture && entry.city === city);
  const status = matches ? "ok" : entries.length ? "mismatch" : "unknown code";
  console.log([code, prefecture, city, status].join(","));
}
