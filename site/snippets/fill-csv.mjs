import { autocomplete } from "@kurashina-design/machi-postal";

// Read the postal codes as text: as numbers they would lose their leading zeros.
const rows = [["1", "1000001"], ["2", "０６０－０８１０"], ["3", "011-0951"], ["4", "0000000"]];

console.log("id,postal_code,prefecture,city,town,note");
for (const [id, code] of rows) {
  const address = autocomplete(code);
  const { prefecture = "", city = "", town = "" } = address ?? {};
  console.log([id, code, prefecture, city, town, address ? address.emptyReason ?? "" : "not_found"].join(","));
}
