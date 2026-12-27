from machi_postal import lookup

for code in ["060-8621", "100-8370", "100-0001"]:
    businesses = [entry for entry in lookup(code) if entry.business_name is not None]
    print(f"{code}: {len(businesses)}")
    for entry in businesses[:3]:
        print(f"  {entry.business_name} | {entry.prefecture}{entry.city}{entry.town}{entry.street}")
