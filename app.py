"""Sanjivani — router with top navbar (Home > Assessment > Results > Learn)."""

import streamlit as st

st.set_page_config(
    page_title="Sanjivani · Diabetes Risk Predictor",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "About": "Sanjivani — transparent diabetes-risk screening aid. Screening only, not a diagnosis.",
    },
)

home = st.Page("views/home.py", title="Home", icon="🏠", url_path="home", default=True)
assessment = st.Page("views/assessment.py", title="Assessment", icon="📝", url_path="assessment")
results = st.Page("views/results.py", title="Results", icon="📊", url_path="results")
learn = st.Page("views/learn.py", title="Learn", icon="📚", url_path="learn")

nav = st.navigation(
    {"Screening": [home, assessment, results], "Transparency": [learn]},
    position="top",
)
nav.run()
