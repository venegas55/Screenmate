# 🛡️ ScreenerMate: Gemini CLI Context (v0.2.0-alpha)

## 📌 Project Overview
High-performance SLR tool for deduplication and screening. 
**Current Status:** Alpha v0.2.0 (Full RIS Export Cycle).

## 🛠️ Core Tech
- **UI:** Streamlit
- **Data:** Pandas
- **Algorithms:** `thefuzz` (`token_sort_ratio` @ 90% threshold), Hybrid DOI-matching.
- **Parsing/Export:** `rispy` + `utf-8-sig` for BOM support and Zotero compatibility.

## 📂 Architecture Summary
- `app.py`: UI & State. Includes Dual Export (CSV/RIS) and Manual Review UI.
- `utils/loaders.py`: Robust RIS loading with count validation. Includes `export_to_ris` with 2025 standard compliance and list field normalization.
- `utils/deduplicator.py`: 
    - Hybrid Logic: DOI (Primary) -> Fuzzy Title (Secondary).
    - Skip "Untitled" in fuzzy matching to prevent false positives.
    - Metadata Merging: Keeps longest abstract, heals "Untitled" titles via DOI-match.

## 📋 v0.2.0 Milestone (Verified)
- **Full Round-Trip:** Upload RIS -> Deduplicate -> Export RIS.
- **Zotero Compatibility:** Verified with `utf-8-sig` encoding and standard tag mapping (DO, AU, T1).
- **Bug Fix:** Handled `unknown_tag` recursion error in `rispy` by filtering standard keys.
- **Manual Review:** Improved sorting and decision persistence.

## 🚀 Roadmap
- [ ] Gemini-based screening (Title/Abstract).
- [ ] BibTeX Support.
