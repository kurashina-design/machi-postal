// The demos run index.js through modules/postal-engine.ts. This compares them with the npm package itself,
// for every postal code in the data, for the shared cases, and for inputs of every accepted form.
//
//   npm test
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import test from "node:test";
import { createJiti } from "jiti";
import { build } from "vite";

const root = new URL("../../", import.meta.url);
const library = createRequire(import.meta.url)("../../index.js");
const { dataDir, postalEngine } = await createJiti(import.meta.url).import("../modules/postal-engine.ts");

const bundle = await build({
  configFile: false,
  logLevel: "error",
  plugins: [postalEngine()],
  build: { write: false, rollupOptions: { input: "virtual:machi-postal", preserveEntrySignatures: "strict" } },
});
const { code } = [bundle].flat()[0].output[0];
const engine = await import(`data:text/javascript;base64,${Buffer.from(code).toString("base64")}`);

const lines = (path) => readFileSync(new URL(path, root), "utf8").split("\n").slice(1).filter(Boolean);
const same = (input) => {
  assert.deepEqual(engine.lookup(input), library.lookup(input), JSON.stringify(input));
  assert.deepEqual(engine.autocomplete(input), library.autocomplete(input), JSON.stringify(input));
};

const names = readdirSync(dataDir).filter((name) => name.endsWith(".tsv"));
for (let i = 0; i < 1000; i++) engine.files.set(String(i).padStart(3, "0"), null);
for (const name of names) {
  engine.files.set(name.slice(0, 3), new Uint8Array(readFileSync(`${dataDir}/${name}`)));
}

test("the bundle uses nothing from Node.js", () => {
  assert.doesNotMatch(code, /from\s*["']node:|import\(["']node:/);
});

test("the list of files matches the data", () => {
  assert.deepEqual([...engine.prefixes].sort(), names.map((name) => name.slice(0, 3)).sort());
});

test("every postal code, and its neighbor, gives the library's result", () => {
  const codes = new Set();
  for (const name of names) {
    for (const row of readFileSync(`${dataDir}/${name}`, "utf8").split("\n")) {
      if (row) codes.add(row.slice(0, 7));
    }
  }
  for (const value of codes) {
    same(value);
    same(String((Number(value) + 1) % 10_000_000).padStart(7, "0"));
  }
  assert.ok(codes.size > 140_000);
  console.log(`${codes.size} postal codes compared`);
});

test("shared cases and inputs", () => {
  for (const line of lines("tests/cases.tsv")) same(line.split("\t")[0]);
  for (const line of lines("tests/inputs.tsv")) {
    same(line.split("\t")[0].replace(/\\u([0-9a-f]{4})/g, (_, hex) => String.fromCharCode(parseInt(hex, 16))));
  }
  for (const value of [null, undefined]) same(value);
  for (const value of [1000001, {}]) {
    assert.throws(() => engine.lookup(value), TypeError);
    assert.throws(() => engine.autocomplete(value), TypeError);
  }
});
