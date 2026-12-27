import { autocomplete, lookup } from "@kurashina-design/machi-postal";

for (const code of ["100-0001", "004-0000", "498-0000"]) {
  const reason = autocomplete(code)?.emptyReason;
  if (reason === "multiple_cities" || reason === "multiple_prefectures") {
    // Several entries can name the same city, so remove duplicates.
    const options = new Set(lookup(code).map((entry) => `${entry.prefecture} ${entry.city}`));
    console.log(`${code}: choose from ${[...options].join(" / ")}`);
  } else {
    console.log(`${code}: nothing to choose`);
  }
}
