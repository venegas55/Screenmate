# 🛡️ ScreenerMate: Gemini CLI Context (v0.1.0-alpha)

## 📌 Project Overview
High-performance SLR tool for deduplication and screening. 
**Current Status:** Alpha v0.1.0 (Deduplication parity with Rayyan).

## 🛠️ Core Tech
- **UI:** Streamlit
- **Data:** Pandas
- **Algorithms:** `thefuzz` (`token_sort_ratio` @ 90% threshold), Hybrid DOI-matching.
- **Parsing:** `rispy` + `utf-8-sig` for BOM support.

## 📂 Architecture Summary
- `app.py`: UI & State. Simplified Alpha UI (removed slider).
- `utils/ris_parser.py`: Robust RIS loading with count validation (TY-tag vs Parsed).
- `utils/deduplicator.py`: 
    - Hybrid Logic: DOI (Primary) -> Fuzzy Title (Secondary).
    - Skip "Untitled" in fuzzy matching to prevent false positives.
    - Metadata Merging: Keeps longest abstract, heals "Untitled" titles via DOI-match.

## 📋 Alpha Milestone (Verified)
- Handles UTF-8 BOM encoding issues.
- Successfully parsed 384/384 records from WoS/Scopus test set.
- Identified 63 duplicate sets (126 records) accurately.
- Title recovery for malformed/incomplete RIS exports.

## 🚀 Roadmap
- [ ] Gemini-based screening (Title/Abstract).
- [ ] BibTeX Support.
- [ ] Export back to RIS.
