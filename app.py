import streamlit as st
import pandas as pd
from utils.ris_parser import load_ris_to_df
from utils.deduplicator import find_duplicates, merge_duplicates

st.set_page_config(page_title="ScreenerMate", layout="wide")

st.title("🛡️ ScreenerMate")
st.subheader("Systematic Literature Review Tool (Deduplication Phase)")

uploaded_files = st.file_uploader("Upload your .ris files", type="ris", accept_multiple_files=True)

if uploaded_files:
    dfs = []
    for uploaded_file in uploaded_files:
        df = load_ris_to_df(uploaded_file)
        if isinstance(df, pd.DataFrame):
            dfs.append(df)
        else:
            st.error(f"Error loading {uploaded_file.name}: {df}")
            
    if dfs:
        main_df = pd.concat(dfs, ignore_index=True)
        st.write(f"Total citations loaded: **{len(main_df)}**")
        
        # Deduplication settings
        st.divider()
        st.write("### 🔍 Duplicate Detection")
        threshold = st.slider("Title Similarity Threshold (%)", min_value=70, max_value=100, value=90)
        
        if st.button("Search for Duplicates"):
            duplicate_groups = find_duplicates(main_df, title_threshold=threshold)
            st.session_state['duplicate_groups'] = duplicate_groups
            
            if duplicate_groups:
                st.warning(f"Found **{len(duplicate_groups)}** sets of duplicates.")
                
                # Show a preview of the duplicates
                for group in duplicate_groups[:5]: # Show top 5 sets
                    with st.expander(f"Group: {main_df.iloc[group[0]]['primary_title'][:100]}..."):
                        st.table(main_df.iloc[group][['primary_title', 'year', 'doi']])
                
                if len(duplicate_groups) > 5:
                    st.write(f"... and {len(duplicate_groups)-5} more.")
            else:
                st.success("No duplicates found with current threshold!")

        # Merging section
        if 'duplicate_groups' in st.session_state and st.session_state['duplicate_groups']:
            if st.button("✨ Merge & Clean Dataset"):
                cleaned_df = merge_duplicates(main_df, st.session_state['duplicate_groups'])
                st.success(f"Merged successfully! Cleaned dataset size: **{len(cleaned_df)}** citations.")
                
                # Download button
                csv = cleaned_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download Cleaned Dataset (CSV)",
                    data=csv,
                    file_name="cleaned_citations.csv",
                    mime="text/csv",
                )
                
                # We could also export back to RIS here with some effort
