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

## 📂 Project Structure
- `app.py`: Main Streamlit entry point.
- `utils/`: Core logic for RIS parsing and deduplication.
- `data/`: Local storage for citations (ignored by git to protect data privacy).
- `requirements.txt`: Pin-pointed dependencies.

## 📑 Methodological Note for SLR
If using this tool for a published SLR, please cite the specific version used. The benchmarking results against established tools (like Rayyan) should be documented in your "Search Strategy" audit trail.
