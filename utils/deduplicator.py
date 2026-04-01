from thefuzz import fuzz
import pandas as pd

def find_duplicates(df, title_threshold=90):
    duplicates = []
    # Create a copy to track processed records
    processed = [False] * len(df)
    
    for i in range(len(df)):
        if processed[i]: continue
        
        group = [i]
        raw_title_i = str(df.iloc[i]['primary_title']).strip().lower()
        # Use normalized_title from the df if available, otherwise calculate it
        title_i = str(df.iloc[i].get('normalized_title', raw_title_i))
        year_i = str(df.iloc[i]['year'])
        doi_i = str(df.iloc[i]['doi']).strip().lower()
        
        for j in range(i + 1, len(df)):
            if processed[j]: continue
            
            raw_title_j = str(df.iloc[j]['primary_title']).strip().lower()
            title_j = str(df.iloc[j].get('normalized_title', raw_title_j))
            year_j = str(df.iloc[j]['year'])
            doi_j = str(df.iloc[j]['doi']).strip().lower()
            
            # 1. DOI Matching (High Confidence)
            if doi_i and doi_j and doi_i == doi_j and doi_i != "none" and len(doi_i) > 5:
                group.append(j)
                processed[j] = True
                continue

            # 2. Title Match with token_sort_ratio
            if raw_title_i != "untitled" and raw_title_j != "untitled" and len(title_i) > 10:
                similarity = fuzz.token_sort_ratio(title_i, title_j)
                if similarity >= title_threshold:
                    if year_i == "None" or year_j == "None" or year_i == year_j:
                        group.append(j)
                        processed[j] = True
        
        if len(group) > 1:
            duplicates.append(group)
            
    return duplicates

def merge_single_pair(master_idx, duplicate_idx, df):
    """Merges metadata from duplicate_idx into master_idx and returns the updated master row."""
    master = df.iloc[master_idx].copy()
    duplicate = df.iloc[duplicate_idx]

    # 0. Fill Title if master is "Untitled"
    title_m = str(master['primary_title']).strip().lower()
    title_d = str(duplicate['primary_title']).strip().lower()
    if title_m == "untitled" and title_d != "untitled":
        master['primary_title'] = duplicate['primary_title']
        if 'normalized_title' in master and 'normalized_title' in duplicate:
            master['normalized_title'] = duplicate['normalized_title']

    # 1. Fill DOI
    doi_m = master['doi']
    doi_d = duplicate['doi']
    if (pd.isna(doi_m) or not str(doi_m).strip()) and (not pd.isna(doi_d) and str(doi_d).strip()):
        master['doi'] = doi_d
    
    # 2. Keep the longest abstract
    abs_m = str(master['abstract']) if not pd.isna(master['abstract']) else ""
    abs_d = str(duplicate['abstract']) if not pd.isna(duplicate['abstract']) else ""
    if len(abs_d) > len(abs_m):
        master['abstract'] = duplicate['abstract']
    
    # 3. Fill Authors
    auth_m = str(master['authors']) if not pd.isna(master['authors']) else ""
    auth_d = str(duplicate['authors']) if not pd.isna(duplicate['authors']) else ""
    if not auth_m.strip() and auth_d.strip():
        master['authors'] = duplicate['authors']
    
    return master

def merge_duplicates(df, groups):
    new_df = df.copy()
    indices_to_drop = []
    
    for group in groups:
        master_idx = group[0]
        for duplicate_idx in group[1:]:
            merged_row = merge_single_pair(master_idx, duplicate_idx, df)
            new_df.iloc[master_idx] = merged_row
            indices_to_drop.append(duplicate_idx)
            
    return new_df.drop(indices_to_drop).reset_index(drop=True)
