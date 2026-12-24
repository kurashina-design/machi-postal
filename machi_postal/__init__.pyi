from typing import NamedTuple, Optional, Union


class Address(NamedTuple):
    prefecture: str
    city: str
    town: str


class AutocompleteAddress(NamedTuple):
    prefecture: str
    city: str
    town: str


class OfficeAddress(NamedTuple):
    prefecture: str
    city: str
    town: str
    business_name: str
    street: str


def lookup(code: str) -> list[Union[Address, OfficeAddress]]: ...
def autocomplete(code: str) -> Optional[AutocompleteAddress]: ...
