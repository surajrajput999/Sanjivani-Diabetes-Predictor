"""Learn: transparent model card + limits + sources."""

import numpy as np
import streamlit as st

from src.clinical import SOURCES
from src.model import FEATURE_NAMES, load_model, model_info
from src.ui import footer, inject_css, section_header

inject_css()
model = load_model()
info = model_info(model)

section_header(
    "Learn",
    "How Sanjivani reasons",
    "Every number below is read from the live model file — nothing invented.",
)

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown(
        f"<div class='sv-card'><h3>Algorithm</h3><div class='sv-kpi'>{info['algorithm']}</div>"
        f"<p class='sv-muted'>Features: {info['n_features']} · Classes: {info['classes']}</p></div>",
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        f"<div class='sv-card'><h3>Intercept</h3><div class='sv-kpi'>{info['intercept']:+.3f}</div>"
        "<p class='sv-muted'>Log-odds baseline before features.</p></div>",
        unsafe_allow_html=True,
    )
with m3:
    drift = "⚠️ drift" if info["trained_with"] != info["runtime_sklearn"] else "✓ match"
    st.markdown(
        f"<div class='sv-card'><h3>sklearn</h3><div class='sv-kpi' style='font-size:1.2rem'>"
        f"train {info['trained_with']}<br>run {info['runtime_sklearn']}</div>"
        f"<p class='sv-muted'>{drift} · retrain recommended on drift · "
        f"file ⛨ <code>{info['sha256']}</code></p></div>",
        unsafe_allow_html=True,
    )

st.markdown(
    "<div class='sv-card'><h3>Feature coefficients (measured)</h3>"
    "<p class='sv-muted'>LogisticRegression weights. Sign = direction, "
    "|value| = strength per unit. Largest driver is diabetes pedigree.</p>",
    unsafe_allow_html=True,
)
if info["has_coef"]:
    coef = info["coef"]
    order = np.argsort(np.abs(coef))[::-1]
    for i in order:
        direction = "🔺 raises score" if coef[i] > 0 else "🔻 lowers score"
        st.markdown(
            f"- `{FEATURE_NAMES[i]}`: **{coef[i]:+.4f}** · {direction}"
        )
st.markdown("</div>", unsafe_allow_html=True)

l1, l2 = st.columns(2)
with l1:
    st.markdown(
        "<div class='sv-card'><h3>✔ Appropriate use</h3>"
        "<p>Triage & education. Pre-visit screening. "
        "Tracking how each input moves the score.</p></div>",
        unsafe_allow_html=True,
    )
with l2:
    st.markdown(
        "<div class='sv-card'><h3>✖ Limits</h3>"
        "<p>Not a diagnosis. Uncalibrated probability. Trained on adults 21+ "
        "(Pima cohort) — less reliable outside. No accuracy claim is shown "
        "because none was measured here.</p></div>",
        unsafe_allow_html=True,
    )

with st.expander("📚 Sources for every number"):
    st.markdown(
        "- **Model values** (algorithm, coefs, intercept): read live from "
        "`diabetes_model.sav` (SHA prefix shown above).\n"
        "- **Glucose bands**: ADA 2-hr OGTT <140 / 140–199 / ≥200; "
        "fasting <100 / 100–125 / ≥126.\n"
        "- **BMI**: WHO <18.5 / 18.5–24.9 / 25–29.9 / ≥30.\n"
        "- **BP**: ADA/AHA target <120/80, diastolic ≤80.\n"
        "- **DPF 0.078–2.42, cohort 21+**: Pima dataset codebook.\n"
        "- **Insulin/skinfold**: typical lab intervals, assay-dependent."
    )

st.caption(f"ℹ️ {SOURCES}")
footer()
