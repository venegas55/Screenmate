import rispy
import pandas as pd
import re
import io

class BaseLoader:
    def parse(self, uploaded_file):
        raise NotImplementedError

class RISLoader(BaseLoader):
    def detect_source(self, content):
        if "DB  - Scopus" in content:
            return "Scopus"
        if re.search(r'AN  - WOS:', content):
            return "Web of Science"
        if "DB  - PubMed" in content or "PMID-" in content:
            return "PubMed"
        return "Unknown RIS"

    def parse(self, uploaded_file):
        try:
            raw_data = uploaded_file.getvalue()
            content = None
            # Prioritize utf-8-sig for BOM handling
            for encoding in ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    content = raw_data.decode(encoding)
                    if 'TY  -' in content:
                        break
                except Exception:
                    continue
            
            if content is None:
                return None, "Error: Could not decode file."

            entries = rispy.loads(content)
            if not entries:
                return None, "Error: No citations found."
                
            source = self.detect_source(content)
            df = pd.DataFrame(entries)
            
            # Standard mapping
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
            
            # Cleaning
            def clean_year(y):
                if pd.isna(y) or y is None: return "None"
                match = re.search(r'\d{4}', str(y))
                return match.group(0) if match else "None"
                
            df['year'] = df['year'].apply(clean_year)
            df['primary_title'] = df['primary_title'].fillna("Untitled")
            df['abstract'] = df['abstract'].fillna("")
            df['doi'] = df['doi'].fillna("")
            df['source'] = source
            
            def normalize_authors(authors):
                if isinstance(authors, list):
                    return "; ".join([str(a) for a in authors])
                return str(authors) if authors else ""
            df['authors'] = df['authors'].apply(normalize_authors)
            
            # Metadata for warning
            raw_ty_count = len(re.findall(r'^\s*TY  -', content, re.MULTILINE))
            warning = None
            if len(entries) < raw_ty_count:
                warning = f"Found {raw_ty_count} records but only parsed {len(entries)}."

            return df, warning
        except Exception as e:
            return None, str(e)

def get_loader(filename):
    if filename.lower().endswith('.ris'):
        return RISLoader()
    # Future: BibTeXLoader, etc.
    return None
