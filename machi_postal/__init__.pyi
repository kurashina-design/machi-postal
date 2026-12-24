from typing import NamedTuple, Optional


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


def lookup(code: Optional[str]) -> list[Address]: ...
def autocomplete(code: Optional[str]) -> Optional[AutocompleteAddress]: ...
