# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0-alpha] - 2026-04-05

### Added
- **RIS Export Support:** Added functionality to export the deduplicated dataset back to `.ris` format, ensuring compatibility with reference managers like Zotero, EndNote, and Mendeley.
- **Dual Export Options:** Users can now choose between CSV and RIS formats for their cleaned datasets.
- **Manual Review UI Improvements:** Enhanced the manual review interface with better layout and sorting options.

### Changed
- **2024-2025 RIS Standard Compliance:** Updated internal mapping to align with modern bibliographic standards (e.g., using `DO` tag for DOIs, handling multi-author lists correctly).
- **Export Encoding:** RIS exports now use `UTF-8 with BOM` (`utf-8-sig`) for maximum compatibility across Windows and macOS platforms.

### Fixed
- **RIS Export Crash:** Resolved an `AttributeError` ('str' object has no attribute 'keys') during RIS generation caused by non-standard metadata tags.
- **Author Normalization:** Improved handling of author lists when converting between internal DataFrames and RIS structures.
- **Empty Field Handling:** Prevented "None" strings from appearing in exported files by properly filtering null/empty metadata.

## [0.1.0-alpha] - 2026-03-20

### Added
- Initial Alpha release.
- Core RIS parsing with BOM support.
- Hybrid DOI and Fuzzy Title deduplication.
- SQLite-based session persistence.
- Basic CSV export.
