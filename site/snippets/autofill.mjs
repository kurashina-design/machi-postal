import { autocomplete } from "@kurashina-design/machi-postal";

const form = { prefecture: "", city: "", town: "" };
let filled = { ...form };

// An empty result clears only what the last search filled in, never what the user typed.
function fill(code) {
  const address = autocomplete(code);
  if (!address) return;
  for (const name of Object.keys(form)) {
    if (address[name] || form[name] === filled[name]) form[name] = address[name];
  }
  filled = address;
}
const show = () => console.log(Object.entries(form).map(([name, value]) => `${name}="${value}"`).join(" "));

fill("100-0001");
show();
fill("011-0951"); // several towns
show();
form.town = "土崎港古川町"; // typed by the user
fill("０１１－０９５１"); // the same code, typed again
show();
