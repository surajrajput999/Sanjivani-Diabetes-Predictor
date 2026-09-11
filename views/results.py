"""Results: risk gauge + confidence + contributions + next steps."""

import pandas as pd
import streamlit as st

from src import clinical
from src.clinical import FIELD_SPECS, SOURCES
from src.model import FEATURE_NAMES, load_model, log_odds_contributions, risk_band
from src.ui import footer, inject_css, section_header

inject_css()
model = load_model()

section_header("Results", "Your screening score", "Score only — not a diagnosis.")

inputs = st.session_state.get("sv_inputs")
result = st.session_state.get("sv_result")

if not inputs or not result:
    st.markdown("<div class='sv-card'>", unsafe_allow_html=True)
    st.info("No screening yet. Complete the assessment form first.")
    if st.button("Go to assessment →", type="primary", use_container_width=True):
        st.switch_page("views/assessment.py")
    st.markdown("</div>", unsafe_allow_html=True)
    footer()
    st.stop()

risk = float(result["risk_pct"])
conf = float(result["confidence_pct"])
pred = int(result["prediction"])
band_name, _ = risk_band(risk)

c1, c2 = st.columns(2)
with c1:
    verdict = "⚠️ **Above-threshold pattern**" if pred == 1 else "✅ **Below-threshold pattern**"
    color = "#C0392B" if pred == 1 else "#0B7A55"
    st.markdown(
        f"<div class='sv-card'><h3>Model class</h3>"
        f"<div class='sv-kpi' style='color:{color}'>{verdict}</div>"
        f"<p class='sv-muted'>Band: <b>{band_name}</b> · "
        + (f"Confidence {conf:.1f}% (predicted-class probability)"
           if result["has_proba"] else "Class only (no probability output)")
        + "</p></div>",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"<div class='sv-card'><h3>Diabetes risk score</h3>"
        f"<div class='sv-kpi'>{risk:.1f}%</div>"
        "<p class='sv-muted'>Uncalibrated screening probability — "
        "use for triage, not diagnosis.</p></div>",
        unsafe_allow_html=True,
    )
    st.progress(int(round(max(0.0, min(100.0, risk)))), text=f"Risk: {risk:.1f}%")

st.markdown("<div class='sv-card'><h3>📋 Values you entered</h3>", unsafe_allow_html=True)
val_cols = st.columns(4)
for i, key in enumerate(FEATURE_NAMES):
    spec = FIELD_SPECS[key]
    with val_cols[i % 4]:
        st.metric(
            spec["label"],
            f"{inputs[key]:g} {spec['unit']}",
            clinical.band(key, float(inputs[key])),
        )
st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    "<div class='sv-card'><h3>🔍 What pushed the score</h3>"
    "<p class='sv-muted'>Linear log-odds contributions (coef × value). "
    "Positive pushes the score up; negative pulls it down. "
    "Association, not causation.</p>",
    unsafe_allow_html=True,
)
contrib = log_odds_contributions(model, [inputs[k] for k in FEATURE_NAMES])
if contrib is not None:
    styled = contrib.rename(
        columns={
            "Feature": "Feature",
            "Value": "Value",
            "Coef": "Coef",
            "Contribution": "Log-odds",
            "Impact": "Direction",
        }
    )
    st.dataframe(styled, hide_index=True, use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

n1, n2 = st.columns(2)
with n1:
    st.markdown(
        "<div class='sv-card'><h3>✅ If below threshold</h3>"
        "<p>Maintain healthy weight, 150 min/week activity, repeat screening yearly "
        "or sooner if symptoms appear.</p></div>",
        unsafe_allow_html=True,
    )
with n2:
    st.markdown(
        "<div class='sv-card'><h3>⚠️ If above threshold</h3>"
        "<p>Book fasting glucose / HbA1c testing promptly — especially if Glucose "
        "≥126 fasting or ≥200 (2-hr), or symptoms: thirst, frequent urination, fatigue.</p></div>",
        unsafe_allow_html=True,
    )

cA, cB = st.columns(2)
with cA:
    if st.button("↩ Edit values", use_container_width=True):
        st.switch_page("views/assessment.py")
with cB:
    if st.button("Learn how the model works →", type="primary", use_container_width=True):
        st.switch_page("views/learn.py")

st.caption(f"ℹ️ {SOURCES}")
st.caption("⚠️ Screening tool only. Always consult a medical professional for diagnosis.")
footer()
