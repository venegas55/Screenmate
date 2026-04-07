# 🛡️ ScreenerMate

ScreenerMate is a high-performance, AI-assisted Systematic Literature Review (SLR) tool designed to streamline the deduplication, screening, and data extraction phases of evidence synthesis.

## 🚀 Engineering Approach
To ensure reproducibility and methodological rigor for peer-reviewed publication, this project follows these standards:
- **Environment Isolation:** Uses Python Virtual Environments (`venv`) to ensure dependencies are localized and version-controlled.
- **Modular Architecture:** Logic is separated into `utils` (parsers, algorithms) and the `app` (UI/UX) to facilitate testing and AI integration.
- **Open Science Ready:** Designed for easy export to GitHub and Zenodo for DOI generation.

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.10 or higher
- Git

### 2. Clone and Initialize Environment
```bash
# Navigate to the project directory
cd ScreenerMate

# Create a virtual environment
python3 -m venv venv

# Activate the environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# .\venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the Application
```bash
streamlit run app.py
```

---

## 📖 User Manual: v0.2.0-alpha

### 🎯 What ScreenerMate Does
ScreenerMate is designed to automate the most tedious parts of a Systematic Literature Review (SLR) during the **Identification** and **Screening** phases (PRISMA workflow). 

Key capabilities include:
1.  **Multi-Source Integration:** Load `.ris` files from different databases (WoS, Scopus, PubMed, etc.) simultaneously.
2.  **BOM-Aware Parsing:** Handles different file encodings (including UTF-8 with BOM) to ensure **zero record loss**.
3.  **Hybrid Deduplication:** 
    *   **DOI Match:** Instant high-confidence merging for records with identical DOIs.
    *   **Fuzzy Title Match:** Uses the `token_sort_ratio` algorithm to find duplicates even if titles have different punctuation or word order.
4.  **Metadata Recovery:** Automatically "heals" records by merging information. If one record has an abstract and the other doesn't, or if one is "Untitled" but its duplicate has a title, ScreenerMate keeps the most complete version.
5.  **Reference Manager Compatibility:** Exports cleaned datasets back to `.ris` format, fully compatible with Zotero, EndNote, and Mendeley.

### 🧠 Deduplication Methodology
ScreenerMate categorizes potential duplicates into three **Confidence Zones** based on title similarity (`token_sort_ratio`):

*   **🟢 Green Zone (95% - 100%):** High Confidence. These records are nearly identical, differing only by minor formatting (e.g., extra spaces, casing). Recommended for **Quick Auto-Merge**.
*   **🟡 Yellow Zone (85% - 94%):** Medium Confidence. These records share the same core title but may have variations in punctuation, subtitles, or character encoding. **Manual Review** or careful auto-merging is recommended.
*   **🔴 Red Zone (< 85%):** Low Confidence. These are potential false positives identified by the algorithm. They require **Manual Verification** to ensure unique studies are not accidentally merged.

---

### 🛠️ Step-by-Step Usage

#### 1. Uploading Files
*   Launch the app with `streamlit run app.py`.
*   Click **"Browse files"** or drag-and-drop your `.ris` exports into the upload area.
*   You can upload multiple files at once (e.g., `wos.ris` and `scopus.ris`).
*   Click **"🚀 Load and Analyze Files"**. The app will display the total count of citations found.

#### 2. Duplicate Detection
*   Review the **"Dataset Summary"** to see total records per source.
*   Click **"Search for Duplicates"**. ScreenerMate will analyze every record using the hybrid DOI/Title logic.
*   If duplicates are found, the app will show the number of **Duplicate Sets** found and categorize them by similarity.

#### 3. Resolving Duplicates
*   **Auto-Merge Zones:** Use the "Quick Auto-Merge Green" or "Auto-Merge Yellow" buttons to resolve high-confidence matches instantly.
*   **Manual Review:** Click **"👁️ Start Manual Review"** to go through sets one by one. You can choose to "Keep A", "Keep B", "Merge", or mark them as "Not Duplicates".
*   **Merge Logic:** Preserves the longest abstract, fills in missing DOIs, and heals "Untitled" records.

#### 4. Exporting the Results
*   Once cleaned, scroll to the bottom of the dashboard.
*   **📥 Download Current Dataset (RIS):** Best for importing back into Zotero/Mendeley for title/abstract screening.
*   **📥 Download Current Dataset (CSV):** Best for documentation or manual extraction in Excel.

---

## 📂 Project Structure
- `app.py`: Main Streamlit entry point.
- `utils/`: Core logic for RIS parsing and deduplication.
- `data/`: Local storage for session state (ignored by git).
- `requirements.txt`: Pin-pointed dependencies.

## 📑 Changelog
See [CHANGELOG.md](./CHANGELOG.md) for a full list of updates and fixes.

## 📜 Methodological Note for SLR
If using this tool for a published SLR, please cite version **v0.2.0-alpha**. This version follows the 2024-2025 RIS standards for metadata exchange.
