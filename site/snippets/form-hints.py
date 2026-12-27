from machi_postal import autocomplete, lookup

hints = {
    None: "Enter the rest of the address.",
    "no_town": "Enter the town, if there is one.",
    "multiple_towns": "Enter the town.",
    "multiple_cities": "Choose the city.",
    "multiple_prefectures": "Choose the prefecture and city.",
}

for code in ["170-0014", "060-0000", "441-1324", "004-0000", "498-0000", "000-0000"]:
    address = autocomplete(code)
    hint = hints[address.empty_reason] if address else "Check the postal code."
    # The original text is a hint to read, not a list to choose from.
    if address and address.empty_reason == "multiple_towns":
        hint += f" ({' / '.join(entry.town for entry in lookup(code))})"
    print(f"{code}: {hint}")
