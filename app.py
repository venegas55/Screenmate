import streamlit as st
import pandas as pd
import difflib
from utils.loaders import get_loader, export_to_ris
from utils.deduplicator import find_duplicates, merge_duplicates, merge_single_pair
from utils.persistence import init_db, save_state, load_state, clear_state
from thefuzz import fuzz

st.set_page_config(page_title="ScreenerMate", layout="wide", page_icon="🛡️")

# Initialize DB on start
init_db()

# Initialize session state from DB if available
if 'main_df' not in st.session_state:
    df, groups, idx, to_drop, dropped_titles = load_state()
    if df is not None and not df.empty:
        st.session_state['main_df'] = df
        st.session_state['duplicate_groups'] = groups if groups else []
        st.session_state['current_review_idx'] = idx
        st.session_state['indices_to_drop'] = to_drop
        st.session_state['dropped_titles'] = dropped_titles if dropped_titles else []
        st.session_state['review_mode'] = True if (groups and idx < len(groups)) else False
    else:
        st.session_state['main_df'] = None
        st.session_state['duplicate_groups'] = []
        st.session_state['current_review_idx'] = 0
        st.session_state['indices_to_drop'] = []
        st.session_state['dropped_titles'] = []
        st.session_state['review_mode'] = False

if 'sort_order' not in st.session_state:
    st.session_state['sort_order'] = "Similarity (High -> Low)"

def persist():
    """Helper to sync session state with SQLite."""
    save_state(
        st.session_state['main_df'],
        st.session_state['duplicate_groups'],
        st.session_state['current_review_idx'],
        st.session_state['indices_to_drop'],
        st.session_state['dropped_titles']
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
    st.session_state['dropped_titles'] = []
    reset_review_state()
    st.rerun()

def get_title_diff(a, b):
    """Returns HTML with differences highlighted."""
    s = difflib.SequenceMatcher(None, a, b)
    out_a, out_b = [], []
    for tag, i1, i2, j1, j2 in s.get_opcodes():
        if tag == 'equal':
            out_a.append(a[i1:i2])
            out_b.append(b[j1:j2])
        elif tag == 'replace':
            out_a.append(f'<span style="background-color:rgba(255,0,0,0.3);">{a[i1:i2]}</span>')
            out_b.append(f'<span style="background-color:rgba(0,255,0,0.3);">{b[j1:j2]}</span>')
        elif tag == 'delete':
            out_a.append(f'<span style="background-color:rgba(255,0,0,0.3);">{a[i1:i2]}</span>')
        elif tag == 'insert':
            out_b.append(f'<span style="background-color:rgba(0,255,0,0.3);">{b[j1:j2]}</span>')
    return "".join(out_a), "".join(out_b)

# --- HEADER WITH RESET BUTTON ---
head_col1, head_col2 = st.columns([5, 1])
with head_col1:
    st.title("🛡️ ScreenerMate")
    st.subheader("Systematic Literature Review Tool")

with head_col2:
    st.write("") # Spacer
    if st.button("🗑️ Reset App", help="Delete all data and start a new project"):
        st.session_state['show_reset_confirm'] = True

if st.session_state.get('show_reset_confirm'):
    with st.warning("⚠️ **Warning:** This will permanently delete all uploaded data and review progress."):
        c1, c2 = st.columns(2)
        with c1:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state['show_reset_confirm'] = False
                st.rerun()
        with c2:
            if st.button("🔥 Yes, Delete Everything", use_container_width=True):
                st.session_state['show_reset_confirm'] = False
                delete_all_data()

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
                        df['source_file'] = uploaded_file.name
                        dfs.append(df)
                        if warning: st.warning(f"**{uploaded_file.name}:** {warning}")
                    else:
                        st.error(f"**{uploaded_file.name}:** {warning}")
                else:
                    st.error(f"Unsupported file format: {uploaded_file.name}")
                    
            if dfs:
                st.session_state['main_df'] = pd.concat(dfs, ignore_index=True)
                st.session_state['dropped_titles'] = []
                reset_review_state()
                persist()
                st.rerun()

def generate_summary_report(df, dropped_titles):
    lines = []
    lines.append("🛡️ ScreenerMate Deduplication Summary Report")
    lines.append("==============================================\n")
    
    # Group by source_file (fallback to 'source' if not present)
    source_col = 'source_file' if 'source_file' in df.columns else 'source'
    sources = sorted(df[source_col].unique())
    
    for src in sources:
        src_df = df[df[source_col] == src]
        count = len(src_df)
        lines.append(f"{src}: count ({count})")
        # Sort titles alphabetically for the report
        titles = sorted(src_df['primary_title'].astype(str).tolist())
        for i, title in enumerate(titles, 1):
            lines.append(f"{i}.- {title}")
        lines.append("") # blank line
        
    lines.append(f"Repeated: count ({len(dropped_titles)})")
    # Sort dropped titles alphabetically
    sorted_dropped = sorted([str(t) for t in dropped_titles])
    for i, title in enumerate(sorted_dropped, 1):
        lines.append(f"{i}.- {title}")
        
    return "\n".join(lines)

# --- 2. DASHBOARD / ANALYSIS ---
if st.session_state['main_df'] is not None and not st.session_state['review_mode']:
    main_df = st.session_state['main_df']
    
    st.divider()
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.write("### 📊 Dataset Summary")
        
        dup_indices = set()
        for group in st.session_state['duplicate_groups']:
            for idx in group:
                dup_indices.add(idx)
        
        source_stats = []
        total_recs = 0
        total_dups = 0
        for src in main_df['source'].unique():
            src_df = main_df[main_df['source'] == src]
            total = len(src_df)
            dups = len([i for i in src_df.index if i in dup_indices])
            source_stats.append({"Source": src, "Total Records": total, "Duplicates Found": dups})
            total_recs += total
            total_dups += dups
        
        source_stats.append({"Source": "TOTAL", "Total Records": total_recs, "Duplicates Found": total_dups})
        st.table(pd.DataFrame(source_stats))

    with col2:
        st.write("### 🔍 Duplicate Analysis")
        if st.button("Search for Duplicates"):
            with st.spinner("Analyzing titles..."):
                groups = find_duplicates(main_df)
                st.session_state['duplicate_groups'] = groups
                persist()
                st.rerun()
        
        if st.session_state['duplicate_groups']:
            st.info(f"**Total Duplicate Sets Found:** {len(st.session_state['duplicate_groups'])}")
            st.caption("Each 'set' represents a unique article that appears multiple times in your dataset.")

    if st.session_state['duplicate_groups']:
        groups = st.session_state['duplicate_groups']
        
        # Categorize groups by similarity for Heatmap
        green_groups, yellow_groups, red_groups = [], [], []
        
        for g in groups:
            t1 = main_df.iloc[g[0]].get('normalized_title', str(main_df.iloc[g[0]]['primary_title']))
            t2 = main_df.iloc[g[1]].get('normalized_title', str(main_df.iloc[g[1]]['primary_title']))
            sim = fuzz.token_sort_ratio(str(t1), str(t2))
            
            if sim >= 95: green_groups.append(g)
            elif sim >= 85: yellow_groups.append(g)
            else: red_groups.append(g)

        st.divider()
        st.write("### 🛠️ Resolution Heatmap")
        
        c1, c2, c3 = st.columns(3)
        methodology_green = "High Confidence (95-100%): Likely identical records or minor formatting differences. Safe for quick merging."
        methodology_yellow = "Medium Confidence (85-94%): Potential matches with title variations (e.g., punctuation, subtitles). Review recommended."
        methodology_red = "Low Confidence (<85%): Potential false positives or very different titles. Manual verification required."

        with c1:
            st.success(f"**Green Zone**\n\n{len(green_groups)} sets")
            if green_groups:
                if st.button("⚡ Quick Auto-Merge Green", help=methodology_green):
                    # Capture dropped titles before merging
                    to_drop = [idx for g in green_groups for idx in g[1:]]
                    dropped = main_df.iloc[to_drop]['primary_title'].tolist()
                    st.session_state['dropped_titles'].extend(dropped)
                    
                    new_df = merge_duplicates(main_df, green_groups)
                    st.session_state['main_df'] = new_df
                    st.session_state['duplicate_groups'] = find_duplicates(new_df)
                    persist()
                    st.rerun()
            else:
                st.caption("No green matches remaining.")

        with c2:
            st.warning(f"**Yellow Zone**\n\n{len(yellow_groups)} sets")
            if yellow_groups:
                if st.button("🤝 Auto-Merge Yellow", help=methodology_yellow):
                    # Capture dropped titles before merging
                    to_drop = [idx for g in yellow_groups for idx in g[1:]]
                    dropped = main_df.iloc[to_drop]['primary_title'].tolist()
                    st.session_state['dropped_titles'].extend(dropped)
                    
                    new_df = merge_duplicates(main_df, yellow_groups)
                    st.session_state['main_df'] = new_df
                    st.session_state['duplicate_groups'] = find_duplicates(new_df)
                    persist()
                    st.rerun()
            else:
                st.caption("No yellow matches remaining.")

        with c3:
            st.error(f"**Red Zone**\n\n{len(red_groups)} sets")
            st.markdown(f'<div title="{methodology_red}" style="cursor:help; padding:10px; background-color:rgba(255, 75, 75, 0.1); border-radius:5px;">Manual review only. ℹ️</div>', unsafe_allow_html=True)

        st.divider()
        st.write("### 👁️ Manual Review Settings")
        sc1, sc2 = st.columns(2)
        with sc1:
            sort_opt = st.radio("Review Sorting Order:", 
                                ["Similarity (High -> Low)", "Similarity (Low -> High)", "Title (A-Z)"],
                                index=0 if st.session_state['sort_order'] == "Similarity (High -> Low)" else (1 if st.session_state['sort_order'] == "Similarity (Low -> High)" else 2))
            st.session_state['sort_order'] = sort_opt
            
        with sc2:
            st.write("") # Spacer
            if st.button("👁️ Start Manual Review", use_container_width=True):
                # Sort the groups based on selection before starting
                def get_sim(g):
                    t1 = main_df.iloc[g[0]]['primary_title']
                    t2 = main_df.iloc[g[1]]['primary_title']
                    return fuzz.token_sort_ratio(str(t1), str(t2))
                
                if "Similarity" in sort_opt:
                    groups.sort(key=get_sim, reverse=("High -> Low" in sort_opt))
                else:
                    groups.sort(key=lambda g: str(main_df.iloc[g[0]]['primary_title']).lower())
                
                st.session_state['duplicate_groups'] = groups
                st.session_state['review_mode'] = True
                st.session_state['current_review_idx'] = 0
                persist()
                st.rerun()

    # Export
    st.divider()
    ex_col1, ex_col2, ex_col3 = st.columns(3)
    with ex_col1:
        st.download_button(
            label="📥 Download Current Dataset (CSV)",
            data=main_df.to_csv(index=False).encode('utf-8'),
            file_name="screenermate_export.csv",
            mime="text/csv",
            use_container_width=True
        )
    with ex_col2:
        try:
            ris_data = export_to_ris(main_df)
            st.download_button(
                label="📥 Download Current Dataset (RIS)",
                data=ris_data.encode('utf-8-sig'),
                file_name="screenermate_export.ris",
                mime="application/x-research-info-systems",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Error generating RIS export: {e}")
    with ex_col3:
        report_data = generate_summary_report(main_df, st.session_state.get('dropped_titles', []))
        st.download_button(
            label="📥 Download Summary Report (TXT)",
            data=report_data.encode('utf-8'),
            file_name="screenermate_summary.txt",
            mime="text/plain",
            use_container_width=True
        )

# --- 3. MANUAL REVIEW UI ---
if st.session_state['review_mode'] and st.session_state['duplicate_groups']:
    groups = st.session_state['duplicate_groups']
    idx = st.session_state['current_review_idx']
    
    if idx < len(groups):
        group = groups[idx]
        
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
        
        sim = fuzz.token_sort_ratio(str(row_a['primary_title']), str(row_b['primary_title']))
        diff_a, diff_b = get_title_diff(str(row_a['primary_title']), str(row_b['primary_title']))
        
        st.write(f"**Similarity Score:** `{sim}%` ({st.session_state['sort_order']})")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.info(f"**Option A ({row_a['source']})**")
            st.markdown(f"**Title:** {diff_a}", unsafe_allow_html=True)
            st.write(f"**Authors:** {row_a['authors']}")
            st.write(f"**Year:** {row_a['year']} | **DOI:** {row_a['doi']}")
            with st.expander("Show Abstract"):
                st.write(row_a['abstract'])

        with col_b:
            st.info(f"**Option B ({row_b['source']})**")
            st.markdown(f"**Title:** {diff_b}", unsafe_allow_html=True)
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

        st.write("")
        if st.button("⏭️ Stop and Auto-Merge All Remaining Groups"):
            remaining_groups = groups[idx:]
            # Capture dropped titles before merging
            to_drop = [i for g in remaining_groups for i in g[1:]]
            dropped = st.session_state['main_df'].iloc[to_drop]['primary_title'].tolist()
            st.session_state['dropped_titles'].extend(dropped)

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
            # Capture dropped titles before dropping
            dropped = st.session_state['main_df'].iloc[to_drop]['primary_title'].tolist()
            st.session_state['dropped_titles'].extend(dropped)

            st.session_state['main_df'] = st.session_state['main_df'].drop(to_drop).reset_index(drop=True)
            reset_review_state()
            st.session_state['duplicate_groups'] = []
            st.balloons()
            st.rerun()
