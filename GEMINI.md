# 🛡️ ScreenerMate: Gemini CLI Context

This document provides essential context and instructions for AI agents working on the ScreenerMate project.

## 📌 Project Overview
ScreenerMate is a high-performance, AI-assisted tool for **Systematic Literature Reviews (SLR)**. Its primary function is to automate the deduplication, screening, and data extraction phases of evidence synthesis, ensuring methodological rigor and reproducibility for peer-reviewed publications.

### 🛠️ Core Technologies
- **Frontend:** [Streamlit](https://streamlit.io/) (Python-based UI).
- **Data Handling:** [Pandas](https://pandas.pydata.org/) for citation management.
- **Parsing:** `rispy` for handling `.ris` bibliographic files.
- **Algorithms:** `thefuzz` (Levenshtein distance) using `token_sort_ratio` for robust fuzzy matching.
- **AI Integration:** `google-generativeai` (Gemini API) for advanced screening and extraction tasks.

## 📂 Architectural Structure
The project follows a modular design to separate UI logic from core processing:

- **`app.py`**: The main entry point. Orchestrates the Streamlit interface, file uploads, and high-level workflow.
- **`utils/ris_parser.py`**: Contains logic for loading RIS files into Pandas DataFrames and normalizing citation metadata (titles, years, authors, etc.). It includes sanity checks between raw `TY -` tags and successfully parsed records.
- **`utils/deduplicator.py`**: Implements hybrid deduplication using high-confidence DOI matching and robust `token_sort_ratio` for titles. Includes logic for merging metadata (e.g., keeping the longest abstract, filling missing DOIs/authors).
- **`data/`**: Local storage for citation datasets (ignored by git).

## 🚀 Building and Running
To set up the development environment and run the application:

1.  **Environment Isolation:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # macOS/Linux
    # .\venv\Scripts\activate  # Windows
    ```

2.  **Installation:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Execution:**
    ```bash
    streamlit run app.py
    ```

## 🧪 Development Conventions
- **Modular Logic:** Always place core processing algorithms in the `utils/` directory. Keep `app.py` focused on UI and state management.
- **Data Privacy:** Never commit files in the `data/` directory.
- **Reproducibility:** When adding new features (like AI-assisted screening), ensure the logic is documented and can be audited for SLR "Search Strategy" reports.
- **Dependencies:** If adding new libraries, update `requirements.txt`.

## 📋 Future Roadmap (TODOs)
- [ ] Implement Gemini-based automated title/abstract screening.
- [ ] Add support for BibTeX and other bibliographic formats.
- [ ] Implement a full "Screening" UI where users can accept/reject citations.
- [ ] Export back to RIS format (currently only CSV is supported for export).
