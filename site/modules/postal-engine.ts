import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { addVitePlugin, defineNuxtModule } from "nuxt/kit";
import type { Plugin } from "vite";

const root = fileURLToPath(new URL("../../", import.meta.url));
export const dataDir = `${root}machi_postal/data`;

const ID = "virtual:machi-postal";

/** The part of Buffer and node:fs that index.js uses, on top of files already in memory. */
const shim = `
export const files = new Map();
const decoder = new TextDecoder();
class Buffer extends Uint8Array {
  static alloc(size) { return new Buffer(size); }
  static allocUnsafeSlow(size) { return new Buffer(size); }
  toString(_encoding, start, end) { return decoder.decode(Uint8Array.prototype.subarray.call(this, start, end)); }
}
const modules = {
  "node:path": { join: (...parts) => parts.at(-1) },
  "node:fs": {
    openSync(name) {
      const file = files.get(name.slice(0, 3));
      if (file === undefined) throw new Error(name + " has not been fetched");
      if (file === null) throw Object.assign(new Error(name), { code: "ENOENT" });
      return { file, offset: 0 };
    },
    fstatSync: ({ file }) => ({ size: file.length }),
    readSync(fd, buffer, offset, length) {
      const bytes = fd.file.subarray(fd.offset, fd.offset + length);
      buffer.set(bytes, offset);
      fd.offset += bytes.length;
      return bytes.length;
    },
    closeSync() {},
  },
};
const require = (name) => modules[name];
const __dirname = "";
const exports = {};
`;

/** Counts the postal codes and the business entries in the data. */
function countEntries() {
  const codes = new Set<string>();
  let businesses = 0;
  for (const name of readdirSync(dataDir)) {
    for (const line of readFileSync(`${dataDir}/${name}`, "utf8").split("\n")) {
      if (!line) continue;
      codes.add(line.slice(0, 7));
      // Businesses have two more columns. Ordinary addresses have at most one, added for autocomplete.
      if (line.split("\t").length >= 6) businesses++;
    }
  }
  return { codes: codes.size, businesses };
}

/**
 * Runs the npm package's own index.js in the browser, so the demos cannot differ from the library.
 *
 * The package reads its data files with node:fs. Here those calls read `files` instead, which the page
 * fills with the file for the first three digits before it calls the library (see app/utils/postal.ts).
 */
export function postalEngine(baseURL = "/"): Plugin {
  return {
    name: "machi-postal-engine",
    resolveId: (id) => (id === ID ? `\0${ID}` : undefined),
    load(id, options) {
      if (id !== `\0${ID}`) return;
      this.addWatchFile(`${root}index.js`);
      // Three digits without a file have no postal codes, so the page does not request them.
      const prefixes = readdirSync(dataDir).filter((name) => name.endsWith(".tsv")).map((name) => name.slice(0, 3));
      return [
        shim,
        readFileSync(`${root}index.js`, "utf8"),
        `export const prefixes = new Set(${JSON.stringify(prefixes.join(" "))}.split(" "));`,
        `export const source = ${JSON.stringify(options?.ssr ? dataDir : `${baseURL}data`)};`,
        "export const { lookup, autocomplete } = exports;",
      ].join("\n");
    },
  };
}

export default defineNuxtModule({
  meta: { name: "postal-engine" },
  setup(_options, nuxt) {
    addVitePlugin(postalEngine(nuxt.options.app.baseURL));
    // The data files are published as they are, under /data.
    nuxt.options.nitro.publicAssets = [
      ...(nuxt.options.nitro.publicAssets ?? []),
      { dir: dataDir, baseURL: "/data", maxAge: 0 },
    ];
    nuxt.options.runtimeConfig.public.postalCounts = countEntries();
  },
});
