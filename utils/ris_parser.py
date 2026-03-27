import rispy
import pandas as pd
import re

def normalize_title(title):
    if not isinstance(title, str):
        return ""
    # Remove punctuation, extra spaces, and lowercase
    title = re.sub(r'[^\w\s]', '', title).lower()
    return " ".join(title.split())

def load_ris_to_df(uploaded_file):
    try:
        # Read the RIS content from the uploaded file
        content = uploaded_file.getvalue().decode("utf-8")
        entries = rispy.loads(content)
        df = pd.DataFrame(entries)
        
        # Ensure critical columns exist
        required_cols = ['primary_title', 'secondary_title', 'year', 'abstract', 'doi']
        for col in required_cols:
            if col not in df.columns:
                df[col] = None
        
        # Normalize title for better matching
        df['normalized_title'] = df['primary_title'].apply(normalize_title)
        
        return df
    except Exception as e:
        return f"Error parsing RIS: {str(e)}"
