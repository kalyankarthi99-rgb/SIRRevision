import streamlit as st
import pandas as pd

# --- Page Configuration ---
st.set_page_config(page_title="Voter List Search", layout="wide")

# --- 1. Load Data ---
@st.cache_data
def load_data():
    # Direct export link to your Google Sheet
    sheet_id = "13Z5CsvIFtCJwGLyvQct2V2zTVyCbAmSKgCZBBiyTg9w"
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    
    try:
        df = pd.read_csv(url)
        # Ensure Age is numeric, handling any errors
        df['Age'] = pd.to_numeric(df['Age'], errors='coerce').fillna(0).astype(int)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()

# --- 2. Title and Sidebar ---
st.title("🗳️ Voter List Search Portal")
st.markdown("Search and filter voter information directly from the live Google Sheet.")

st.sidebar.header("Filter Options")

# --- 3. Sidebar Filters ---

# Gender Filter
gender_options = ["All"] + sorted(df['Gender'].unique().tolist())
selected_gender = st.sidebar.selectbox("Select Gender", gender_options)

# Relation Type Filter
relation_options = ["All"] + sorted(df['Relation Type'].unique().tolist())
selected_relation = st.sidebar.selectbox("Select Relation Type", relation_options)

# Age Filter
min_age = int(df['Age'].min())
max_age = int(df['Age'].max())
selected_age_range = st.sidebar.slider("Select Age Range", min_age, max_age, (min_age, max_age))

# House No Filter (Text Input)
house_filter = st.sidebar.text_input("Filter by House No (Exact match)")

# --- 4. Main Search Box ---
search_query = st.text_input("🔍 Search by Name, Relative Name, or EPIC ID", "")

# --- 5. Apply Filters ---
filtered_df = df.copy()

# Filter by Gender
if selected_gender != "All":
    filtered_df = filtered_df[filtered_df['Gender'] == selected_gender]

# Filter by Relation Type
if selected_relation != "All":
    filtered_df = filtered_df[filtered_df['Relation Type'] == selected_relation]

# Filter by Age
filtered_df = filtered_df[
    (filtered_df['Age'] >= selected_age_range[0]) & 
    (filtered_df['Age'] <= selected_age_range[1])
]

# Filter by House No
if house_filter:
    # Convert both to string for comparison
    filtered_df = filtered_df[filtered_df['House No.'].astype(str) == house_filter]

# Search Logic (Case insensitive)
if search_query:
    query = search_query.lower()
    filtered_df = filtered_df[
        filtered_df['Name (Tamil)'].str.lower().str.contains(query, na=False) |
        filtered_df['Relative Name'].str.lower().str.contains(query, na=False) |
        filtered_df['EPIC / Voter ID'].str.lower().str.contains(query, na=False)
    ]

# --- 6. Display Results ---
st.subheader(f"Results: {len(filtered_df)} Voters Found")

if not filtered_df.empty:
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
else:
    st.warning("No records found matching your criteria.")

# --- 7. Download Button ---
# csv = filtered_df.to_csv(index=False).encode('utf-8')
# st.download_button(
#     label="📥 Download Filtered Results as CSV",
#     data=csv,
#     file_name='filtered_voter_list.csv',
#     mime='text/csv',
# )
