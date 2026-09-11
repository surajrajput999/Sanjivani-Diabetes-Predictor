"""Home: hero + workflow + model-facts cards."""

import streamlit as st

from src.model import load_model, model_info
from src.ui import footer, inject_css, section_header

inject_css()

model = load_model()
info = model_info(model)

st.markdown(
    "<div class='sv-hero'>"
    "<h1>🏥 Sanjivani: Diabetes Risk Predictor</h1>"
    "<p>Evidence-linked screening aid. Enter measured lab values, get a "
    "transparent risk score with ADA / WHO reference bands — no dummy data, "
    "every number traces to the model or published cutoffs.</p>"
    "</div>",
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(
        f"<div class='sv-card'><h3>🧬 Model</h3>"
        f"<div class='sv-kpi'>{info['algorithm']}</div>"
        f"<p class='sv-muted'>{info['n_features']} features · classes "
        f"{info['classes']}<br>Intercept {info['intercept']:+.2f}</p></div>",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        "<div class='sv-card'><h3>📏 Reference standard</h3>"
        "<div class='sv-kpi'>ADA · WHO</div>"
        "<p class='sv-muted'>2-hr OGTT bands, fasting bands, "
        "BMI & BP targets shown inline on every field.</p></div>",
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        "<div class='sv-card'><h3>🔒 Safety-first</h3>"
        "<div class='sv-kpi'>Screening only</div>"
        "<p class='sv-muted'>Zero-traps, range checks & out-of-distribution "
        "warnings before any score is shown.</p></div>",
        unsafe_allow_html=True,
    )

section_header(
    "Workflow",
    "How a screening flows",
    "Home → Assessment → Results → Learn. Use the top navbar to move.",
)
s1, s2, s3, s4 = st.columns(4)
for col, n, t, d in [
    (s1, "1", "Assess", "Grouped clinical form with live reference bands."),
    (s2, "2", "Validate", " Impossible zeros blocked, OOD flagged."),
    (s3, "3", "Score", "Risk gauge + confidence + log-odds table."),
    (s4, "4", "Learn", "Coefficients, limits & next steps."),
]:
    with col:
        st.markdown(
            f"<div class='sv-card'><h3>{n} · {t}</h3>"
            f"<p class='sv-muted'>{d}</p></div>",
            unsafe_allow_html=True,
        )

st.markdown("<div class='sv-card'>", unsafe_allow_html=True)
section_header("Start", "Ready for a screening?", "Takes ~1 minute. Keep lab reports handy.")
if st.button("Start assessment →", type="primary", use_container_width=True):
    st.switch_page("views/assessment.py")
st.markdown("</div>", unsafe_allow_html=True)

footer()
