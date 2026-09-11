"""Assessment: validated clinical form (grouped cards) -> Results."""

import streamlit as st

from src import clinical
from src.clinical import FIELD_SPECS, ORDER, SOURCES
from src.model import FEATURE_NAMES, load_model, predict
from src.ui import footer, inject_css, section_header

inject_css()
model = load_model()

section_header(
    "Assessment",
    "Enter measured values",
    "Defaults are a healthy-adult example — overwrite with lab values. "
    "Zeros are blocked where 0 meant *missing* in the source data.",
)

if "sv_inputs" not in st.session_state:
    st.session_state["sv_inputs"] = {k: FIELD_SPECS[k]["default"] for k in ORDER}

groups = {
    "🩸 Metabolic labs": ["Glucose", "Insulin"],
    "❤️ Body measures": ["BloodPressure", "BMI", "SkinThickness"],
    "📋 History & context": ["Pregnancies", "DiabetesPedigreeFunction", "Age"],
}

with st.form("assessment", border=False):
    collected: dict[str, float] = {}
    for gtitle, keys in groups.items():
        st.markdown(f"<div class='sv-card'><h3>{gtitle}</h3>", unsafe_allow_html=True)
        cols = st.columns(2)
        for i, key in enumerate(keys):
            spec = FIELD_SPECS[key]
            with cols[i % 2]:
                is_float = isinstance(spec["step"], float) or key in (
                    "BMI",
                    "DiabetesPedigreeFunction",
                )
                val = st.number_input(
                    f"{spec['label']} ({spec['unit']})",
                    min_value=float(spec["min"]),
                    max_value=float(spec["max"]),
                    value=float(st.session_state["sv_inputs"].get(key, spec["default"])),
                    step=float(spec["step"]),
                    format="%.3f" if key == "DiabetesPedigreeFunction" else ("%.1f" if key == "BMI" else "%d"),
                    help=f"{spec['help']} | {spec['ref']}",
                    key=f"in_{key}",
                )
                collected[key] = float(val)
                st.caption(f"📏 {spec['ref']} · band: **{clinical.band(key, float(val))}**")
        st.markdown("</div>", unsafe_allow_html=True)

    submitted = st.form_submit_button(
        "Calculate diabetes risk →", type="primary", use_container_width=True
    )

if submitted:
    errors, warnings = clinical.validate(collected)
    if errors:
        st.error("**Fix these before scoring:**")
        for e in errors:
            st.error(f"• {e}")
    else:
        for w in warnings:
            st.warning(f"⚠️ {w}")
        try:
            with st.spinner("Scoring…"):
                result = predict(model, [collected[k] for k in FEATURE_NAMES])
        except RuntimeError as e:
            st.error(str(e))
        else:
            st.session_state["sv_inputs"] = dict(collected)
            st.session_state["sv_result"] = result
            st.success("Scored. Opening results…")
            st.switch_page("views/results.py")

st.caption(f"ℹ️ {SOURCES}")
footer()
