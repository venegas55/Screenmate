# 🛡️ ScreenerMate: Gemini CLI Context

This document provides essential context and instructions for AI agents working on the ScreenerMate project.

## 📌 Project Overview
ScreenerMate is a high-performance, AI-assisted tool for **Systematic Literature Reviews (SLR)**. Current version: **v0.1.0-alpha (Rayyan-Matched Deduplication)**.

### 🛠️ Core Technologies
- **Frontend:** [Streamlit](https://streamlit.io/) (Python-based UI).
- **Data Handling:** [Pandas](https://pandas.pydata.org/) for citation management.
- **Parsing:** `rispy` with `utf-8-sig` support for BOM handling.
- **Algorithms:** `thefuzz` using `token_sort_ratio` for robust fuzzy matching (hardcoded to 90% threshold to match Rayyan criteria).
- **AI Integration:** `google-generativeai` (Gemini API) for advanced screening and extraction tasks.

## 📂 Architectural Structure
The project follows a modular design:

- **`app.py`**: Orchestrates the Streamlit interface. UI simplified for Alpha (removed threshold slider).
- **`utils/ris_parser.py`**: Handles RIS loading with robust encoding detection and record-count validation.
- **`utils/deduplicator.py`**: Implements hybrid deduplication:
    1.  **DOI Match:** Instant merge for identical DOIs.
    2.  **Fuzzy Title Match:** Locked at 90% `token_sort_ratio`. Skips "Untitled" records to prevent false positives.
    3.  **Metadata Recovery:** Restores titles and metadata from duplicates during merge.
- **`data/`**: Local storage for citation datasets (ignored by git).

## 🚀 Building and Running
1. `python3 -m venv venv && source venv/bin/activate`
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

## 📋 Alpha Milestone (v0.1.0-alpha)
- ✅ Matches Rayyan deduplication results for 300+ record datasets.
- ✅ Handles malformed RIS files and BOM encodings.
- ✅ Hybrid DOI/Title deduplication logic.
- ✅ Clean metadata merging (keeps longest abstract, fills missing DOIs).

## 🚀 Future Roadmap (TODOs)
- [ ] Implement Gemini-based automated title/abstract screening.
- [ ] Add support for BibTeX and other bibliographic formats.
- [ ] Implement a full "Screening" UI where users can accept/reject citations.
- [ ] Export back to RIS format.
