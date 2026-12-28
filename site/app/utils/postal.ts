import { autocomplete, files, lookup, prefixes, source } from "virtual:machi-postal";
import type { Address, AutocompleteAddress } from "../../../index";

export type { Address, AutocompleteAddress };

export interface PostalResult {
  autocomplete: AutocompleteAddress | null;
  lookup: Address[];
}

const requests = new Map<string, Promise<void>>();

async function read(prefix: string): Promise<Uint8Array> {
  if (import.meta.server) {
    const { readFile } = await import("node:fs/promises");
    return readFile(`${source}/${prefix}.tsv`);
  }
  const response = await fetch(`${source}/${prefix}.tsv`);
  if (!response.ok) throw new Error(`${response.url}: ${response.status}`);
  return new Uint8Array(await response.arrayBuffer());
}

/** The first three digits of the text. The library itself decides whether the text is a postal code. */
function prefixOf(code: string) {
  return code.normalize("NFKC").replace(/[^0-9]/g, "").slice(0, 3);
}

/**
 * Calls the library after fetching the one data file it will read.
 * The postal code is never sent: only the name of the file, its first three digits.
 */
export async function searchPostal(code: string): Promise<PostalResult> {
  const prefix = prefixOf(code);
  if (prefix.length === 3 && !files.has(prefix)) {
    if (!prefixes.has(prefix)) files.set(prefix, null);
    else {
      let request = requests.get(prefix);
      if (!request) {
        request = read(prefix).then((file) => { files.set(prefix, file); }).finally(() => requests.delete(prefix));
        requests.set(prefix, request);
      }
      await request;
    }
  }
  return { autocomplete: autocomplete(code), lookup: lookup(code) };
}
