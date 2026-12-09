import streamlit as st
from pathlib import Path
from jobfeed.feed import load, search

st.set_page_config(page_title="Fresher Job Feed", layout="centered")

@st.cache_data
def load_jobs():
    data_path = Path(__file__).resolve().parent / "data" / "jobs.json"
    return load(data_path)

jobs = load_jobs()
all_fresher = search(jobs, fresher_only=True)
cities = ["All cities"] + sorted({j["city"] for j in all_fresher})

col1, col2 = st.columns([2, 1])
query = col1.text_input("Search role", placeholder="e.g. analyst, backend, intern")
selected_city = col2.selectbox("City", cities)

city_arg = None if selected_city == "All cities" else selected_city
results = search(jobs, city=city_arg, role_contains=query, fresher_only=True)
st.caption(f"Showing {len(results)} fresher jobs")

for j in results:
    with st.container(border=True):
        st.markdown(f"### {j['title']}")
        st.write(f"**{j['company']}** · {j['city']}")
        st.caption(f"{j['experience']} · Posted {j['posted_on']}")
        st.link_button("Apply", j["url"], use_container_width=True)
