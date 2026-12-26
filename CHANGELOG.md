# Changelog

[日本語](CHANGELOG.ja.md)

All notable changes to machi-postal are recorded here. The Java, Node.js, and
Python packages are released together under the same version number.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/):

- **Major** — changes that break the API.
- **Minor** — new features and updates of the bundled Japan Post data.
- **Patch** — fixes that do not change the bundled data.

## [Unreleased]

### Added

- `lookup` returns every entry for a postal code, including the postal codes
  assigned to individual businesses.
- `autocomplete` returns the part of the address that every entry shares, for
  filling in forms.
- Packages for Java 8+, Node.js 22+ (with TypeScript definitions), and
  Python 3.9+, with the same bundled data and no runtime dependencies.
