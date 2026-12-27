from machi_postal import autocomplete, lookup

for code in ["100-0001", "004-0000", "498-0000"]:
    address = autocomplete(code)
    if address and address.empty_reason in ("multiple_cities", "multiple_prefectures"):
        # Several entries can name the same city, so remove duplicates.
        options = dict.fromkeys(f"{entry.prefecture} {entry.city}" for entry in lookup(code))
        print(f"{code}: choose from {' / '.join(options)}")
    else:
        print(f"{code}: nothing to choose")
