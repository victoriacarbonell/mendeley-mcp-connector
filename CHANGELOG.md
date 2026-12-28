# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Before 1.0,
minor versions may include breaking changes.

## [Unreleased]

## [0.1.1] - 2026-12-28

### Changed

- Relicensed under the PolyForm Strict License 1.0.0: you may read and run the
  software unmodified for noncommercial purposes, but not modify or distribute it.
  Version 0.1.0 remains available under the PolyForm Noncommercial License 1.0.0.

### Fixed

- BibTeX generated locally (used when Mendeley does not return it) no longer escapes
  characters in DOIs and URLs, which could break links such as `10.1234/abc_12`.
- Organisations in locally generated BibTeX are kept as a single author or editor, even
  if the name contains "and" or commas.

## [0.1.0] - 2026-12-15

First public release. Tested with Claude Desktop on Windows with real Mendeley libraries;
CI runs on Windows, macOS and Linux.

### Added

- OAuth 2.0 login (`auth login`) with your own Mendeley app, a local callback on
  `127.0.0.1` and an OAuth `state` check.
- Credential storage in the system keyring, with an owner-only file fallback, and
  automatic token refresh.
- `auth status`, `auth logout` and a read-only `doctor` command that checks which API
  features work for your account.
- MCP server over stdio (`serve`) for Claude Desktop and other MCP clients.
- Ten MCP tools, none of which can delete data:
  - `search_library` and `get_document`: search by words, title, author, year range or
    DOI, ignoring case and accents.
  - `add_document_by_doi` and `add_document_manual`: add references from the Mendeley
    catalog or by hand, refusing duplicates unless explicitly allowed.
  - `list_folders`, `create_folder`, `add_to_folder` and `list_folder_documents`.
  - `attach_pdf`: upload a local PDF, skipping files that are already attached.
  - `export_bibtex`: BibTeX for a folder (optionally with its subfolders) or a selection,
    returned in the chat or written to a new `.bib` file that never overwrites an
    existing one.
- HTTP client with rate-limit retries and pagination that sends credentials only to
  `https://api.mendeley.com`.

[Unreleased]: https://github.com/victoriacarbonell/mendeley-mcp-connector/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/victoriacarbonell/mendeley-mcp-connector/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/victoriacarbonell/mendeley-mcp-connector/releases/tag/v0.1.0
