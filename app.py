import streamlit as st
import pandas as pd
from utils.loaders import get_loader
from utils.deduplicator import find_duplicates, merge_duplicates, merge_single_pair
from utils.persistence import init_db, save_state, load_state, clear_state
from thefuzz import fuzz

st.set_page_config(page_title="ScreenerMate", layout="wide", page_icon="🛡️")

# Initialize DB on start
init_db()

st.title("🛡️ ScreenerMate")
st.subheader("Systematic Literature Review Tool")

# Initialize session state from DB if available
if 'main_df' not in st.session_state:
    df, groups, idx, to_drop = load_state()
    st.session_state['main_df'] = df
    st.session_state['duplicate_groups'] = groups if groups else []
    st.session_state['current_review_idx'] = idx
    st.session_state['indices_to_drop'] = to_drop
    st.session_state['review_mode'] = True if (groups and idx < len(groups)) else False

def persist():
    """Helper to sync session state with SQLite."""
    save_state(
        st.session_state['main_df'],
        st.session_state['duplicate_groups'],
        st.session_state['current_review_idx'],
        st.session_state['indices_to_drop']
    )

def reset_review_state():
    st.session_state['review_mode'] = False
    st.session_state['current_review_idx'] = 0
    st.session_state['indices_to_drop'] = []
    persist()

def delete_all_data():
    clear_state()
    st.session_state['main_df'] = None
    st.session_state['duplicate_groups'] = []
    reset_review_state()
    st.rerun()

# --- SIDEBAR (Persistent Controls) ---
with st.sidebar:
    st.write("### ⚙️ Session Controls")
    if st.button("🗑️ Clear All Data & Start Over"):
        if st.checkbox("Confirm deletion?"):
            delete_all_data()
    
    if st.session_state['main_df'] is not None:
        st.write("---")
        st.write(f"**Loaded Records:** {len(st.session_state['main_df'])}")
        if st.session_state['duplicate_groups']:
            st.write(f"**Duplicates Pending:** {len(st.session_state['duplicate_groups'])}")

# --- 1. UPLOAD SECTION ---
if not st.session_state['review_mode'] and st.session_state['main_df'] is None:
    uploaded_files = st.file_uploader("Upload your bibliographic files (.ris)", type="ris", accept_multiple_files=True)

    if uploaded_files:
        if st.button("🚀 Load and Analyze Files"):
            dfs = []
            for uploaded_file in uploaded_files:
                loader = get_loader(uploaded_file.name)
                if loader:
                    df, warning = loader.parse(uploaded_file)
                    if df is not None:
                        dfs.append(df)
                        if warning: st.warning(f"**{uploaded_file.name}:** {warning}")
                    else:
                        st.error(f"**{uploaded_file.name}:** {warning}")
                else:
                    st.error(f"Unsupported file format: {uploaded_file.name}")
                    
            if dfs:
                st.session_state['main_df'] = pd.concat(dfs, ignore_index=True)
                reset_review_state()
                persist()
                st.rerun()

# --- 2. DASHBOARD / ANALYSIS ---
if st.session_state['main_df'] is not None and not st.session_state['review_mode']:
    main_df = st.session_state['main_df']
    
    st.divider()
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.write("### 📊 Dataset Summary")
        source_counts = main_df['source'].value_counts()
        st.dataframe(source_counts, use_container_width=True)

    with col2:
        st.write("### 🔍 Duplicate Analysis")
        if st.button("Search for Duplicates"):
            with st.spinner("Analyzing titles..."):
                groups = find_duplicates(main_df)
                st.session_state['duplicate_groups'] = groups
                persist()
                st.rerun()

    if st.session_state['duplicate_groups']:
        groups = st.session_state['duplicate_groups']
        
        # Categorize groups by similarity for Heatmap
        green_groups, yellow_groups, red_groups = [], [], []
        
        for g in groups:
            # Check similarity of the first pair in the group for categorization
            t1 = main_df.iloc[g[0]].get('normalized_title', str(main_df.iloc[g[0]]['primary_title']))
            t2 = main_df.iloc[g[1]].get('normalized_title', str(main_df.iloc[g[1]]['primary_title']))
            sim = fuzz.token_sort_ratio(str(t1), str(t2))
            
            if sim >= 95: green_groups.append(g)
            elif sim >= 85: yellow_groups.append(g)
            else: red_groups.append(g)

        st.divider()
        st.write("### 🛠️ Resolution Heatmap")
        
        # UI Heatmap Columns
        c1, c2, c3 = st.columns(3)
        
        with c1:
            st.success(f"**High Confidence**\n\n{len(green_groups)} sets (95-100%)")
            if green_groups and st.button("⚡ Quick Auto-Merge Green"):
                new_df = merge_duplicates(main_df, green_groups)
                st.session_state['main_df'] = new_df
                # Recalculate remaining groups
                st.session_state['duplicate_groups'] = find_duplicates(new_df)
                persist()
                st.rerun()

        with c2:
            st.warning(f"**Medium Confidence**\n\n{len(yellow_groups)} sets (85-94%)")
            if yellow_groups and st.button("🤝 Auto-Merge Yellow"):
                new_df = merge_duplicates(main_df, yellow_groups)
                st.session_state['main_df'] = new_df
                st.session_state['duplicate_groups'] = find_duplicates(new_df)
                persist()
                st.rerun()

        with c3:
            st.error(f"**Low Confidence**\n\n{len(red_groups)} sets (<85%)")
            st.info("Manual review recommended for this zone.")

        if st.button("👁️ Start Manual Review (All Zones)", use_container_width=True):
            st.session_state['review_mode'] = True
            st.session_state['current_review_idx'] = 0
            persist()
            st.rerun()

    # Export
    st.divider()
    st.download_button(
        label="📥 Download Current Dataset (CSV)",
        data=main_df.to_csv(index=False).encode('utf-8'),
        file_name="screenermate_export.csv",
        mime="text/csv",
    )

# --- 3. MANUAL REVIEW UI ---
if st.session_state['review_mode'] and st.session_state['duplicate_groups']:
    groups = st.session_state['duplicate_groups']
    idx = st.session_state['current_review_idx']
    
    if idx < len(groups):
        group = groups[idx]
        
        # Header with navigation
        col_head_1, col_head_2 = st.columns([3, 1])
        with col_head_1:
            st.write(f"### 🧐 Reviewing Set {idx + 1} of {len(groups)}")
            st.progress((idx) / len(groups))
        with col_head_2:
            if st.button("⬅️ Back to Dashboard"):
                st.session_state['review_mode'] = False
                persist()
                st.rerun()

        master_idx = group[0]
        dup_idx = group[1]
        
        row_a = st.session_state['main_df'].iloc[master_idx]
        row_b = st.session_state['main_df'].iloc[dup_idx]
        
        # Calculate similarity for live display
        sim = fuzz.token_sort_ratio(str(row_a['primary_title']), str(row_b['primary_title']))
        st.write(f"**Similarity Score:** `{sim}%`")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.info(f"**Option A ({row_a['source']})**")
            st.write(f"**Title:** {row_a['primary_title']}")
            st.write(f"**Authors:** {row_a['authors']}")
            st.write(f"**Year:** {row_a['year']} | **DOI:** {row_a['doi']}")
            with st.expander("Show Abstract"):
                st.write(row_a['abstract'])

        with col_b:
            st.info(f"**Option B ({row_b['source']})**")
            st.write(f"**Title:** {row_b['primary_title']}")
            st.write(f"**Authors:** {row_b['authors']}")
            st.write(f"**Year:** {row_b['year']} | **DOI:** {row_b['doi']}")
            with st.expander("Show Abstract"):
                st.write(row_b['abstract'])

        st.divider()
        act1, act2, act3, act4, act5 = st.columns(5)
        
        with act1:
            if st.button("✅ Keep A"):
                st.session_state['indices_to_drop'].append(int(dup_idx))
                st.session_state['current_review_idx'] += 1
                persist()
                st.rerun()
        with act2:
            if st.button("🤝 Merge"):
                merged_row = merge_single_pair(master_idx, dup_idx, st.session_state['main_df'])
                st.session_state['main_df'].iloc[master_idx] = merged_row
                st.session_state['indices_to_drop'].append(int(dup_idx))
                st.session_state['current_review_idx'] += 1
                persist()
                st.rerun()
        with act3:
            if st.button("✅ Keep B"):
                st.session_state['indices_to_drop'].append(int(master_idx))
                st.session_state['current_review_idx'] += 1
                persist()
                st.rerun()
        with act4:
            if st.button("❌ Not Duplicates"):
                st.session_state['current_review_idx'] += 1
                persist()
                st.rerun()
        with act5:
            if st.button("⏩ Skip for Now"):
                st.session_state['current_review_idx'] += 1
                persist()
                st.rerun()

        # Emergency Merge All
        st.write("")
        if st.button("⏭️ Stop and Auto-Merge All Remaining Groups"):
            remaining_groups = groups[idx:]
            new_df = merge_duplicates(st.session_state['main_df'], remaining_groups)
            st.session_state['main_df'] = new_df
            reset_review_state()
            st.session_state['duplicate_groups'] = []
            st.success("All remaining groups merged automatically!")
            st.rerun()
                
    else:
        st.success("✅ All duplicates reviewed!")
        if st.button("Finish and Apply Changes"):
            to_drop = list(set(st.session_state['indices_to_drop']))
            st.session_state['main_df'] = st.session_state['main_df'].drop(to_drop).reset_index(drop=True)
            reset_review_state()
            st.session_state['duplicate_groups'] = []
            st.balloons()
            st.rerun()
