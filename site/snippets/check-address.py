from machi_postal import lookup

# Stored rows: the postal code, prefecture, and city.
rows = [
    ("100-0001", "東京都", "千代田区"),
    ("060-0000", "北海道", "札幌市北区"),
    ("498-0000", "愛知県", "弥富市"),
    ("000-0000", "東京都", "港区"),
]

for code, prefecture, city in rows:
    entries = lookup(code)
    # A code can cover several cities, so one matching entry is enough.
    matches = any((entry.prefecture, entry.city) == (prefecture, city) for entry in entries)
    status = "ok" if matches else "mismatch" if entries else "unknown code"
    print(",".join([code, prefecture, city, status]))
