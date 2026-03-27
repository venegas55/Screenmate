from thefuzz import fuzz
import pandas as pd

def find_duplicates(df, title_threshold=90):
    duplicates = []
    # Create a copy to track processed records
    processed = [False] * len(df)
    
    for i in range(len(df)):
        if processed[i]: continue
        
        group = [i]
        title_i = str(df.iloc[i]['normalized_title'])
        year_i = str(df.iloc[i]['year'])
        
        for j in range(i + 1, len(df)):
            if processed[j]: continue
            
            title_j = str(df.iloc[j]['normalized_title'])
            year_j = str(df.iloc[j]['year'])
            
            # Match on title similarity
            similarity = fuzz.ratio(title_i, title_j)
            
            # Simple matching logic: high title similarity and same/no year
            if similarity >= title_threshold:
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
            # 1. Fill DOI if master is missing it
            if not df.iloc[master_idx]['doi'] and df.iloc[duplicate_idx]['doi']:
                new_df.at[master_idx, 'doi'] = df.iloc[duplicate_idx]['doi']
            
            # 2. Keep the longest abstract (usually more complete)
            abs_m = str(df.iloc[master_idx]['abstract'])
            abs_d = str(df.iloc[duplicate_idx]['abstract'])
            if len(abs_d) > len(abs_m):
                new_df.at[master_idx, 'abstract'] = df.iloc[duplicate_idx]['abstract']
                
            indices_to_drop.append(duplicate_idx)
            
    return new_df.drop(indices_to_drop).reset_index(drop=True)
