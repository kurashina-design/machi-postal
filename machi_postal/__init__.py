"""Offline lookup of Japanese postal codes."""
import os
from bisect import bisect_left
from collections import namedtuple
from functools import lru_cache


# Static types are in __init__.pyi, so typing is not imported at run time.
Address = namedtuple("Address", "prefecture city town business_name street", defaults=(None, None))
Address.__doc__ = """One entry of the Japan Post data, as published.

town is the original text, which can be a notice such as 以下に掲載がない場合.
business_name and street are None for an ordinary address.
"""
AutocompleteAddress = namedtuple("AutocompleteAddress", "prefecture city town empty_reason")
AutocompleteAddress.__doc__ = """The part of an address shared by every entry of a postal code.

Undetermined fields are empty. For some high-rise buildings, town includes
the building name and floor.

empty_reason is None if every field is filled. Otherwise it says why the first
empty field is empty: "multiple_prefectures" or "multiple_cities" if the entries
differ there (lookup() returns the candidates), "multiple_towns" if there are
several town names (lookup() returns the original text; one entry can name
several towns), or "no_town" if the Japan Post data names no town for the code.
"""

# Keep the accepted characters in sync with the other languages.
_SPACES = "\t\n\r \u00a0\u3000"
_HYPHENS = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u30fc\uff0d\uff70"
_DIGITS = {0xFF10 + i: 0x30 + i for i in range(10)}

_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
_ON_DISK = os.path.isdir(_DATA_DIR)


@lru_cache(maxsize=16)
def _index(prefix):
    name = prefix + ".tsv"
    if _ON_DISK:
        try:
            with open(os.path.join(_DATA_DIR, name), "rb") as stream:
                return stream.read().splitlines()
        except FileNotFoundError:
            return []

    # ZIP imports do not expose the package data as ordinary files.
    from importlib.resources import files

    path = files(__package__).joinpath("data").joinpath(name)
    return path.read_bytes().splitlines() if path.is_file() else []


def _normalize(code):
    """Return seven ASCII digits, or None."""
    if code is None:
        return None
    if not isinstance(code, str):
        raise TypeError("code must be a string")
    code = code.strip(_SPACES)
    if code.startswith("\u3012"):
        code = code[1:].lstrip(_SPACES)
    if len(code) == 8 and code[3] in _HYPHENS:
        code = code[:3] + code[4:]
    if len(code) != 7:
        return None
    if not code.isascii():
        code = code.translate(_DIGITS)
    return code if code.isascii() and code.isdigit() else None


def _find(code):
    code = _normalize(code)
    if code is None:
        return (), b"", 0
    rows = _index(code[:3])
    key = code.encode("ascii")
    return rows, key, bisect_left(rows, key)


def lookup(code):
    """Return every entry for a postal code, or an empty list if there is none.

    Accepts seven digits with an optional hyphen after the third. Full-width
    characters, a leading 〒, and surrounding spaces are also accepted.
    None gives an empty list; any other non-string raises TypeError.
    """
    rows, key, pos = _find(code)
    results = []
    while pos < len(rows) and rows[pos].startswith(key):
        fields = rows[pos][8:].decode("utf-8").split("\t")
        results.append(Address(*fields[:3 if len(fields) < 5 else 5]))
        pos += 1
    return results


def autocomplete(code):
    """Return the address to fill into a form.

    None means that the code is empty, malformed, or unknown. Accepts the same
    input as lookup().
    """
    rows, key, pos = _find(code)
    if pos == len(rows) or not rows[pos].startswith(key):
        return None
    fields = rows[pos][8:].decode("utf-8").split("\t")
    prefecture, city, town = fields[:3]
    if len(fields) in (4, 6):
        tag = fields[-1]
        if tag == "0":
            return AutocompleteAddress("", "", "", "multiple_prefectures")
        if tag == "1":
            return AutocompleteAddress(prefecture, "", "", "multiple_cities")
        if tag == "4":
            return AutocompleteAddress(prefecture, city, "", "multiple_towns")
        town = tag[1:]
    return AutocompleteAddress(prefecture, city, town, None if town else "no_town")
