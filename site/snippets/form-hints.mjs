import { autocomplete, lookup } from "@kurashina-design/machi-postal";

const hints = {
  no_town: "Enter the town, if there is one.",
  multiple_towns: "Enter the town.",
  multiple_cities: "Choose the city.",
  multiple_prefectures: "Choose the prefecture and city.",
};

for (const code of ["170-0014", "060-0000", "441-1324", "004-0000", "498-0000", "000-0000"]) {
  const address = autocomplete(code);
  let hint = address ? hints[address.emptyReason] ?? "Enter the rest of the address." : "Check the postal code.";
  // The original text is a hint to read, not a list to choose from.
  if (address?.emptyReason === "multiple_towns") {
    hint += ` (${lookup(code).map((entry) => entry.town).join(" / ")})`;
  }
  console.log(`${code}: ${hint}`);
}
