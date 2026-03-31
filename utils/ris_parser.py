import rispy
import pandas as pd
import re
import numpy as np

def normalize_title(title):
    if not isinstance(title, str):
        return ""
    # Remove punctuation, extra spaces, and lowercase
    title = re.sub(r'[^\w\s]', '', title).lower()
    return " ".join(title.split())

def load_ris_to_df(uploaded_file):
    try:
        # Try multiple encodings for the RIS file
        raw_data = uploaded_file.getvalue()
        content = None
        for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1']:
            try:
                content = raw_data.decode(encoding)
                # Quick check if it looks like RIS
                if 'TY  -' in content:
                    break
            except Exception:
                continue
        
        if content is None:
            return None, "Error: Could not decode file. Please ensure it is a valid RIS file."

        entries = rispy.loads(content)
        if not entries:
            return None, "Error: No citations found in the file."
            
        # Count raw TY - occurrences for debugging
        # Use a more robust regex that allows for some whitespace
        raw_ty_count = len(re.findall(r'^\s*TY  -', content, re.MULTILINE))
        
        warning = None
        if len(entries) < raw_ty_count:
            warning = f"Found {raw_ty_count} records in raw text but only parsed {len(entries)}. One or more records might be malformed."
            
        df = pd.DataFrame(entries)
        
        # Normalize column names: rispy maps differently sometimes
        mapping = {
            'primary_title': ['primary_title', 'title', 'T1', 'TI'],
            'year': ['year', 'publication_year', 'PY', 'Y1'],
            'abstract': ['abstract', 'notes_abstract', 'AB', 'N2'],
            'doi': ['doi', 'DO'],
            'authors': ['authors', 'AU', 'A1']
        }
        
        for standard, candidates in mapping.items():
            if standard not in df.columns:
                for cand in candidates:
                    if cand in df.columns:
                        df[standard] = df[cand]
                        break
                else:
                    df[standard] = None
        
        # Clean up Year
        def clean_year(y):
            if pd.isna(y) or y is None: return "None"
            match = re.search(r'\d{4}', str(y))
            return match.group(0) if match else "None"
            
        df['year'] = df['year'].apply(clean_year)
        df['primary_title'] = df['primary_title'].fillna("Untitled")
        df['normalized_title'] = df['primary_title'].apply(normalize_title)
        df['abstract'] = df['abstract'].fillna("")
        df['doi'] = df['doi'].fillna("")
        
        def normalize_authors(authors):
            if isinstance(authors, list):
                return "; ".join([str(a) for a in authors])
            return str(authors) if authors else ""
            
        df['authors'] = df['authors'].apply(normalize_authors)
        
        return df, warning
    except Exception as e:
        return None, f"Error parsing RIS: {str(e)}"
