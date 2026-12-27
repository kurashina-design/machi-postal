from machi_postal import autocomplete

# Read the postal codes as text: as numbers they would lose their leading zeros.
rows = [("1", "1000001"), ("2", "０６０－０８１０"), ("3", "011-0951"), ("4", "0000000")]

print("id,postal_code,prefecture,city,town,note")
for row_id, code in rows:
    address = autocomplete(code)
    values = address if address else ("", "", "", "not_found")
    print(",".join([row_id, code, *(value or "" for value in values)]))
