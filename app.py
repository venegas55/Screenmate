import streamlit as st
import pandas as pd
from utils.ris_parser import load_ris_to_df
from utils.deduplicator import find_duplicates, merge_duplicates

st.set_page_config(page_title="ScreenerMate", layout="wide", page_icon="🛡️")

st.title("🛡️ ScreenerMate")
st.subheader("Systematic Literature Review Tool (Deduplication Phase)")

# Initialize session state
if 'main_df' not in st.session_state:
    st.session_state['main_df'] = None
if 'duplicate_groups' not in st.session_state:
    st.session_state['duplicate_groups'] = []

uploaded_files = st.file_uploader("Upload your .ris files", type="ris", accept_multiple_files=True)

if uploaded_files:
    if st.button("🚀 Load and Process Files"):
        dfs = []
        for uploaded_file in uploaded_files:
            df, warning = load_ris_to_df(uploaded_file)
            if df is not None:
                dfs.append(df)
                if warning:
                    st.warning(f"**Warning in {uploaded_file.name}:** {warning}")
            else:
                st.error(f"**Error in {uploaded_file.name}:** {warning}")
                
        if dfs:
            st.session_state['main_df'] = pd.concat(dfs, ignore_index=True)
            st.session_state['duplicate_groups'] = [] # Reset duplicates on new load
            st.success(f"Successfully loaded **{len(st.session_state['main_df'])}** citations.")

if st.session_state['main_df'] is not None:
    main_df = st.session_state['main_df']
    st.write(f"Current dataset size: **{len(main_df)}** citations.")
    
    # Deduplication settings
    st.divider()
    st.write("### 🔍 Duplicate Detection")
    col1, col2 = st.columns([2, 1])
    with col1:
        threshold = st.slider("Title Similarity Threshold (%)", min_value=70, max_value=100, value=90, 
                             help="Higher means more exact matches. 90% is a good balance for SLRs.")
    
    if st.button("Search for Duplicates"):
        with st.spinner("Analyzing titles..."):
            duplicate_groups = find_duplicates(main_df, title_threshold=threshold)
            st.session_state['duplicate_groups'] = duplicate_groups
            
            if duplicate_groups:
                st.warning(f"Found **{len(duplicate_groups)}** sets of potential duplicates.")
            else:
                st.success("No duplicates found with current threshold!")

    # Merging and Review section
    if st.session_state['duplicate_groups']:
        duplicate_groups = st.session_state['duplicate_groups']
        
        with st.expander("👁️ Preview Duplicate Groups (Top 10)"):
            for i, group in enumerate(duplicate_groups[:10]):
                st.write(f"**Group {i+1}**")
                st.table(main_df.iloc[group][['primary_title', 'year', 'doi']].fillna("-"))
        
        if st.button("✨ Merge & Clean Dataset"):
            with st.spinner("Merging metadata..."):
                cleaned_df = merge_duplicates(main_df, duplicate_groups)
                st.session_state['main_df'] = cleaned_df
                st.session_state['duplicate_groups'] = [] # Clear duplicates after merge
                st.balloons()
                st.success(f"Merged successfully! New dataset size: **{len(cleaned_df)}** citations.")
    
    # Export Section
    st.divider()
    st.write("### 📥 Export Result")
    csv = main_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Current Dataset (CSV)",
        data=csv,
        file_name="screenermate_citations.csv",
        mime="text/csv",
    )
else:
    st.info("Please upload one or more .ris files to begin.")
