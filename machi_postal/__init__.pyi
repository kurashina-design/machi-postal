from typing import Literal, NamedTuple, Optional


class Address(NamedTuple):
    prefecture: str
    city: str
    town: str
    business_name: Optional[str] = None
    street: Optional[str] = None


class AutocompleteAddress(NamedTuple):
    prefecture: str
    city: str
    town: str
    empty_reason: Optional[
        Literal["multiple_prefectures", "multiple_cities", "multiple_towns", "no_town"]
    ]


def lookup(code: Optional[str]) -> list[Address]: ...
def autocomplete(code: Optional[str]) -> Optional[AutocompleteAddress]: ...
