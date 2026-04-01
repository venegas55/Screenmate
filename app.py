import streamlit as st
import pandas as pd
from utils.loaders import get_loader
from utils.deduplicator import find_duplicates, merge_duplicates, merge_single_pair

st.set_page_config(page_title="ScreenerMate", layout="wide", page_icon="🛡️")

st.title("🛡️ ScreenerMate")
st.subheader("Systematic Literature Review Tool")

# Initialize session state
if 'main_df' not in st.session_state:
    st.session_state['main_df'] = None
if 'duplicate_groups' not in st.session_state:
    st.session_state['duplicate_groups'] = []
if 'review_mode' not in st.session_state:
    st.session_state['review_mode'] = False
if 'current_review_idx' not in st.session_state:
    st.session_state['current_review_idx'] = 0
if 'indices_to_drop' not in st.session_state:
    st.session_state['indices_to_drop'] = []

def reset_review_state():
    st.session_state['review_mode'] = False
    st.session_state['current_review_idx'] = 0
    st.session_state['indices_to_drop'] = []

# --- 1. UPLOAD SECTION ---
if not st.session_state['review_mode']:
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
                st.session_state['duplicate_groups'] = []
                st.success(f"Successfully loaded **{len(st.session_state['main_df'])}** citations.")

# --- 2. DASHBOARD / ANALYSIS ---
if st.session_state['main_df'] is not None and not st.session_state['review_mode']:
    main_df = st.session_state['main_df']
    
    st.divider()
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.write("### 📊 Dataset Summary")
        source_counts = main_df['source'].value_counts()
        st.dataframe(source_counts, use_container_width=True)
        st.write(f"**Total Records:** {len(main_df)}")

    with col2:
        st.write("### 🔍 Duplicate Analysis")
        if st.button("Analyze Duplicates"):
            with st.spinner("Searching for duplicates..."):
                duplicate_groups = find_duplicates(main_df)
                st.session_state['duplicate_groups'] = duplicate_groups
                if duplicate_groups:
                    st.warning(f"Found **{len(duplicate_groups)}** sets of potential duplicates.")
                else:
                    st.success("No duplicates found!")

    if st.session_state['duplicate_groups']:
        st.divider()
        st.write("### 🛠️ Resolution Options")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("✨ Auto-Merge All (High Confidence)"):
                with st.spinner("Merging..."):
                    cleaned_df = merge_duplicates(main_df, st.session_state['duplicate_groups'])
                    st.session_state['main_df'] = cleaned_df
                    st.session_state['duplicate_groups'] = []
                    st.success("Auto-merge complete!")
                    st.rerun()
        with c2:
            if st.button("👁️ Manually Review Duplicates"):
                st.session_state['review_mode'] = True
                st.session_state['current_review_idx'] = 0
                st.session_state['indices_to_drop'] = []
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
        st.write(f"### 🧐 Reviewing Duplicate Set {idx + 1} of {len(groups)}")
        
        # For simplicity in Alpha, we review pairs. If a group has 3+, we handle them sequentially.
        # Here we just take the first two in the group for comparison.
        master_idx = group[0]
        dup_idx = group[1]
        
        row_a = st.session_state['main_df'].iloc[master_idx]
        row_b = st.session_state['main_df'].iloc[dup_idx]
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.info(f"**Option A (Source: {row_a['source']})**")
            st.write(f"**Title:** {row_a['primary_title']}")
            st.write(f"**Authors:** {row_a['authors']}")
            st.write(f"**Year:** {row_a['year']} | **DOI:** {row_a['doi']}")
            st.write(f"**Abstract:** {row_a['abstract'][:500]}...")

        with col_b:
            st.info(f"**Option B (Source: {row_b['source']})**")
            st.write(f"**Title:** {row_b['primary_title']}")
            st.write(f"**Authors:** {row_b['authors']}")
            st.write(f"**Year:** {row_b['year']} | **DOI:** {row_b['doi']}")
            st.write(f"**Abstract:** {row_b['abstract'][:500]}...")

        st.divider()
        act1, act2, act3, act4 = st.columns(4)
        
        with act1:
            if st.button("✅ Keep A Only"):
                st.session_state['indices_to_drop'].append(dup_idx)
                st.session_state['current_review_idx'] += 1
                st.rerun()
        with act2:
            if st.button("🤝 Merge Records"):
                merged_row = merge_single_pair(master_idx, dup_idx, st.session_state['main_df'])
                st.session_state['main_df'].iloc[master_idx] = merged_row
                st.session_state['indices_to_drop'].append(dup_idx)
                st.session_state['current_review_idx'] += 1
                st.rerun()
        with act3:
            if st.button("✅ Keep B Only"):
                st.session_state['indices_to_drop'].append(master_idx)
                st.session_state['current_review_idx'] += 1
                st.rerun()
        with act4:
            if st.button("❌ Not Duplicates"):
                st.session_state['current_review_idx'] += 1
                st.rerun()
                
    else:
        # Review Finished
        st.success("✅ All duplicates reviewed!")
        if st.button("Finish and Apply Changes"):
            to_drop = st.session_state['indices_to_drop']
            st.session_state['main_df'] = st.session_state['main_df'].drop(to_drop).reset_index(drop=True)
            reset_review_state()
            st.session_state['duplicate_groups'] = []
            st.rerun()
