import { lookup } from "@kurashina-design/machi-postal";

for (const code of ["060-8621", "100-8370", "100-0001"]) {
  const businesses = lookup(code).filter((entry) => entry.businessName !== null);
  console.log(`${code}: ${businesses.length}`);
  for (const { businessName, prefecture, city, town, street } of businesses.slice(0, 3)) {
    console.log(`  ${businessName} | ${prefecture}${city}${town}${street}`);
  }
}
