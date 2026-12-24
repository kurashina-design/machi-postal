/** One entry of the Japan Post data, as published. */
export interface Address {
  readonly prefecture: string
  readonly city: string
  /** Original text, which can be a notice such as 以下に掲載がない場合. */
  readonly town: string
  /** Business name, or null for an ordinary address. */
  readonly businessName: string | null
  /** Street and building of a business (may be empty), or null for an ordinary address. */
  readonly street: string | null
}

/** The part of an address shared by every entry of a postal code. Undetermined fields are empty. */
export interface AutocompleteAddress {
  readonly prefecture: string
  readonly city: string
  /** Town name. For some high-rise buildings it includes the building name and floor. */
  readonly town: string
}

/**
 * Returns every entry for a postal code, or an empty array if there is none.
 *
 * Accepts seven digits with an optional hyphen after the third. Full-width
 * characters, a leading 〒, and surrounding spaces are also accepted.
 *
 * @throws {TypeError} if code is neither a string, null, nor undefined
 */
export function lookup(code: string | null | undefined): Address[]

/**
 * Returns the address to fill into a form, or null if not even the prefecture can be determined.
 * Accepts the same input as {@link lookup}.
 *
 * @throws {TypeError} if code is neither a string, null, nor undefined
 */
export function autocomplete(code: string | null | undefined): AutocompleteAddress | null
