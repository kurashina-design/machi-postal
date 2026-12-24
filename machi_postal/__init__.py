import os
from bisect import bisect_left
from collections import namedtuple
from functools import lru_cache


Address = namedtuple("Address", "prefecture city town")
AutocompleteAddress = namedtuple("AutocompleteAddress", Address._fields)
AutocompleteAddress.__annotations__ = dict.fromkeys(Address._fields, str)
OfficeAddress = namedtuple("OfficeAddress", "prefecture city town business_name street")
Address.__annotations__ = dict.fromkeys(Address._fields, str)
OfficeAddress.__annotations__ = dict.fromkeys(OfficeAddress._fields, str)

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


def _find(code):
    if not isinstance(code, str):
        raise TypeError("code must be a string")
    if len(code) == 8 and code[3] == "-":
        code = code[:3] + code[4:]
    if len(code) != 7 or not code.isascii() or not code.isdigit():
        return (), b"", 0
    rows = _index(code[:3])
    key = code.encode("ascii")
    return rows, key, bisect_left(rows, key)


def lookup(code: str):
    rows, key, pos = _find(code)
    results = []
    while pos < len(rows) and rows[pos].startswith(key):
        fields = rows[pos][8:].decode("utf-8").split("\t")
        results.append(Address(*fields[:3]) if len(fields) < 5 else OfficeAddress(*fields[:5]))
        pos += 1
    return results


def autocomplete(code: str):
    rows, key, pos = _find(code)
    if pos == len(rows) or not rows[pos].startswith(key):
        return None
    fields = rows[pos][8:].decode("utf-8").split("\t")
    prefecture, city, town = fields[:3]
    if len(fields) in (4, 6):
        tag = fields[-1]
        if tag == "0":
            return None
        if tag == "1":
            city = ""
        town = tag[1:]
    return AutocompleteAddress(prefecture, city, town)
