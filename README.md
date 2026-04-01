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

## 📖 User Manual: v0.1.0-alpha

### 🎯 What ScreenerMate Does
ScreenerMate is designed to automate the most tedious parts of a Systematic Literature Review (SLR) during the **Identification** and **Screening** phases (PRISMA workflow). 

Key capabilities include:
1.  **Multi-Source Integration:** Load `.ris` files from different databases (WoS, Scopus, PubMed, etc.) simultaneously.
2.  **BOM-Aware Parsing:** Handles different file encodings (including UTF-8 with BOM) to ensure **zero record loss**.
3.  **Hybrid Deduplication:** 
    *   **DOI Match:** Instant high-confidence merging for records with identical DOIs.
    *   **Fuzzy Title Match:** Uses the `token_sort_ratio` algorithm (locked at 90% similarity) to find duplicates even if titles have different punctuation or word order.
4.  **Metadata Recovery:** Automatically "heals" records by merging information. If one record has an abstract and the other doesn't, or if one is "Untitled" but its duplicate has a title, ScreenerMate keeps the most complete version.

### 🛠️ Step-by-Step Usage

#### 1. Uploading Files
*   Launch the app with `streamlit run app.py`.
*   Click **"Browse files"** or drag-and-drop your `.ris` exports into the upload area.
*   You can upload multiple files at once (e.g., `wos.ris` and `scopus.ris`).
*   Click **"🚀 Load and Process Files"**. The app will display the total count of citations found.

#### 2. Duplicate Detection
*   Review the **"Current dataset size"**.
*   Click **"Search for Duplicates"**. ScreenerMate will analyze every record using the hybrid DOI/Title logic.
*   If duplicates are found, a warning will show the number of **Duplicate Sets** (unique articles that have more than one copy).

#### 3. Previewing and Merging
*   Open the **"👁️ Preview Duplicate Groups"** expander to see a table of the top 10 potential duplicates. This allows you to verify that the matches are correct before committing.
*   Click **"✨ Merge & Clean Dataset"**. 
*   **What happens during merge:** 
    *   Redundant copies are removed.
    *   The longest abstract is preserved.
    *   Missing DOIs and Authors are filled in from the duplicates.
    *   "Untitled" records are updated with their correct titles if available in a duplicate.

#### 4. Exporting the Results
*   Once cleaned, the **"New dataset size"** will reflect your unique articles.
*   Click **"Download Current Dataset (CSV)"** to save your deduplicated list. This file is ready for the next phase of your SLR (e.g., Title/Abstract screening).

### ⚠️ Troubleshooting
*   **Warning: Record Mismatch:** If the app warns that "Raw TY tags exceed parsed entries," one of your RIS records might be malformed (e.g., missing a required tag or having an extra line break). Check the file in a text editor.
*   **Untitled Articles:** If an article appears as "Untitled," it means the source database (e.g., WoS) did not include a `TI` or `T1` tag. ScreenerMate will attempt to fix this automatically if a duplicate with a title exists.

## 📂 Project Structure
- `app.py`: Main Streamlit entry point.
- `utils/`: Core logic for RIS parsing and deduplication.
- `data/`: Local storage for citations (ignored by git to protect data privacy).
- `requirements.txt`: Pin-pointed dependencies.

## 📑 Methodological Note for SLR
If using this tool for a published SLR, please cite the specific version used. The benchmarking results against established tools (like Rayyan) should be documented in your "Search Strategy" audit trail.

