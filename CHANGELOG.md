# Changelog

[日本語](CHANGELOG.ja.md)

All notable changes to machi-postal are recorded here. The Java, Node.js, and
Python packages are released together under the same version number.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and a version such as `1.20261130.0` has three parts:

- **`1`** — the generation of the API. Only changes that break it raise this number.
- **`20261130`** — the date (Japan time) on which Japan Post published the bundled data.
- **`0`** — the number of further releases with the same date, for fixes,
  compatible additions, or data that Japan Post replaced on the same day.

A range such as `^1.20261130.0` in npm therefore receives new data but no
breaking changes.

## [Unreleased]

## [1.20261228.0] - 2027-01-02

### Changed

- Updated the bundled data to the Japan Post files published on 2026-12-28.

## [1.20261130.0] - 2026-12-27

### Added

- `lookup` returns every entry for a postal code, including the postal codes
  assigned to individual businesses.
- `autocomplete` returns the part of the address that every entry shares, for
  filling in forms, and `emptyReason` (`empty_reason` in Python) says why a
  field is empty.
- Packages for Java 8+, Node.js 22+ (with TypeScript definitions), and
  Python 3.9+, with the same bundled data and no runtime dependencies.
