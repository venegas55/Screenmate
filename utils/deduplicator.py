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
        title_i = str(df.iloc[i]['normalized_title'])
        year_i = str(df.iloc[i]['year'])
        doi_i = str(df.iloc[i]['doi']).strip().lower()
        
        for j in range(i + 1, len(df)):
            if processed[j]: continue
            
            raw_title_j = str(df.iloc[j]['primary_title']).strip().lower()
            title_j = str(df.iloc[j]['normalized_title'])
            year_j = str(df.iloc[j]['year'])
            doi_j = str(df.iloc[j]['doi']).strip().lower()
            
            # 1. DOI Matching (High Confidence)
            if doi_i and doi_j and doi_i == doi_j and doi_i != "none" and len(doi_i) > 5:
                group.append(j)
                processed[j] = True
                continue

            # 2. Title Match with token_sort_ratio (Robust to word order)
            # CRITICAL: Do not match if title is "Untitled" or too generic
            if raw_title_i != "untitled" and raw_title_j != "untitled" and len(title_i) > 10:
                similarity = fuzz.token_sort_ratio(title_i, title_j)
                
                # Simple matching logic: high title similarity and same/no year
                if similarity >= title_threshold:
                    # If years match or one is missing, it's likely a duplicate
                    if year_i == "None" or year_j == "None" or year_i == year_j:
                        group.append(j)
                        processed[j] = True
        
        if len(group) > 1:
            duplicates.append(group)
            
    return duplicates

def merge_duplicates(df, groups):
    # This is where your custom "Rayyan-killer" logic goes
    # We will merge metadata (keeping DOI if available, taking the longest abstract, etc.)
    new_df = df.copy()
    indices_to_drop = []
    
    for group in groups:
        # Keep the first record as the "master"
        master_idx = group[0]
        
        for duplicate_idx in group[1:]:
            # 0. Fill Title if master is "Untitled"
            title_m = str(df.iloc[master_idx]['primary_title']).strip().lower()
            title_d = str(df.iloc[duplicate_idx]['primary_title']).strip().lower()
            if title_m == "untitled" and title_d != "untitled":
                new_df.at[master_idx, 'primary_title'] = df.iloc[duplicate_idx]['primary_title']
                new_df.at[master_idx, 'normalized_title'] = df.iloc[duplicate_idx]['normalized_title']

            # 1. Fill DOI if master is missing it
            doi_m = df.iloc[master_idx]['doi']
            doi_d = df.iloc[duplicate_idx]['doi']
            if (pd.isna(doi_m) or not str(doi_m).strip()) and (not pd.isna(doi_d) and str(doi_d).strip()):
                new_df.at[master_idx, 'doi'] = doi_d
            
            # 2. Keep the longest abstract (usually more complete)
            abs_m = str(df.iloc[master_idx]['abstract']) if not pd.isna(df.iloc[master_idx]['abstract']) else ""
            abs_d = str(df.iloc[duplicate_idx]['abstract']) if not pd.isna(df.iloc[duplicate_idx]['abstract']) else ""
            if len(abs_d) > len(abs_m):
                new_df.at[master_idx, 'abstract'] = df.iloc[duplicate_idx]['abstract']
            
            # 3. Fill Authors if master is missing them
            auth_m = str(df.iloc[master_idx]['authors']) if not pd.isna(df.iloc[master_idx]['authors']) else ""
            auth_d = str(df.iloc[duplicate_idx]['authors']) if not pd.isna(df.iloc[duplicate_idx]['authors']) else ""
            if not auth_m.strip() and auth_d.strip():
                new_df.at[master_idx, 'authors'] = df.iloc[duplicate_idx]['authors']
                
            indices_to_drop.append(duplicate_idx)
            
    return new_df.drop(indices_to_drop).reset_index(drop=True)
