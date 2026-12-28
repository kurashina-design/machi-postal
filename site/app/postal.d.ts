declare module "virtual:machi-postal" {
  /** Data files by their first three digits. null means that no such file exists. */
  export const files: Map<string, Uint8Array | null>;
  /** The first three digits that have a data file. */
  export const prefixes: Set<string>;
  /** Where the data files are: a folder while pages are generated, a URL in the browser. */
  export const source: string;
  export const lookup: typeof import("../../index").lookup;
  export const autocomplete: typeof import("../../index").autocomplete;
}
