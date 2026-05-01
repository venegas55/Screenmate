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
    
    # Table for key-value metadata
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_state(df, duplicate_groups, current_idx, indices_to_drop, dropped_titles):
    """Saves the entire application state to SQLite."""
    if df is None:
        return
        
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Save DataFrame (automatically handles schema)
    df.to_sql('main_df', conn, if_exists='replace', index=False)
    
    # 2. Save other variables in metadata table
    cursor = conn.cursor()
    state_meta = {
        'duplicate_groups': duplicate_groups,
        'current_review_idx': current_idx,
        'indices_to_drop': indices_to_drop,
        'dropped_titles': dropped_titles
    }
    cursor.execute("INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)", 
                   ('app_state', json.dumps(state_meta)))
    
    conn.commit()
    conn.close()

def load_state():
    """Loads the state from SQLite. Returns (df, duplicate_groups, current_idx, indices_to_drop, dropped_titles)."""
    if not os.path.exists(DB_PATH):
        return None, None, 0, [], []
        
    try:
        conn = sqlite3.connect(DB_PATH)
        
        # Check if table exists before reading
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='main_df'")
        if not cursor.fetchone():
            return None, None, 0, [], []

        # Load DF
        df = pd.read_sql('SELECT * FROM main_df', conn)
        
        # Load Meta
        cursor.execute("SELECT value FROM metadata WHERE key='app_state'")
        row = cursor.fetchone()
        
        duplicate_groups, current_idx, indices_to_drop, dropped_titles = [], 0, [], []
        if row:
            try:
                meta = json.loads(row[0])
                duplicate_groups = meta.get('duplicate_groups', [])
                current_idx = meta.get('current_review_idx', 0)
                indices_to_drop = meta.get('indices_to_drop', [])
                dropped_titles = meta.get('dropped_titles', [])
            except:
                pass
            
        conn.close()
        # Important: Ensure index types are correct after SQL recovery
        return df, duplicate_groups, current_idx, indices_to_drop, dropped_titles
    except Exception as e:
        print(f"Error loading state: {e}")
        return None, None, 0, [], []

def clear_state():
    """Deletes the persistence database."""
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except:
            pass
