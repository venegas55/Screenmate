import sqlite3
import pandas as pd
import json
import os

DB_PATH = "data/screenermate_state.db"

def init_db():
    """Initializes the SQLite database for session persistence."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table for the main dataframe
    # We'll store it as a serialized blob or a full table depending on complexity.
    # For Alpha, storing the whole DF as a table is easier to query later.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_state(df, duplicate_groups, current_idx, indices_to_drop):
    """Saves the entire application state to SQLite."""
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Save DataFrame
    df.to_sql('main_df', conn, if_exists='replace', index=False)
    
    # 2. Save other variables in metadata table
    cursor = conn.cursor()
    state_meta = {
        'duplicate_groups': duplicate_groups,
        'current_review_idx': current_idx,
        'indices_to_drop': indices_to_drop
    }
    cursor.execute("INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)", 
                   ('app_state', json.dumps(state_meta)))
    
    conn.commit()
    conn.close()

def load_state():
    """Loads the state from SQLite. Returns (df, duplicate_groups, current_idx, indices_to_drop) or Nones."""
    if not os.path.exists(DB_PATH):
        return None, None, 0, []
        
    try:
        conn = sqlite3.connect(DB_PATH)
        
        # Load DF
        df = pd.read_sql('SELECT * FROM main_df', conn)
        
        # Load Meta
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM metadata WHERE key='app_state'")
        row = cursor.fetchone()
        
        if row:
            meta = json.loads(row[0])
            duplicate_groups = meta.get('duplicate_groups', [])
            current_idx = meta.get('current_review_idx', 0)
            indices_to_drop = meta.get('indices_to_drop', [])
        else:
            duplicate_groups, current_idx, indices_to_drop = [], 0, []
            
        conn.close()
        return df, duplicate_groups, current_idx, indices_to_drop
    except Exception:
        return None, None, 0, []

def clear_state():
    """Deletes the persistence database."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
