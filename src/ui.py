"""Shared UI system: design tokens, responsive CSS, cards, sections, footer."""

from __future__ import annotations

import streamlit as st

GLOBAL_CSS = """
<style>
:root{
  --sv-primary:#0B7A55; --sv-primary-dark:#085C41;
  --sv-bg:#F7FAF9; --sv-card:#FFFFFF; --sv-border:#DCE8E1;
  --sv-text:#10201A; --sv-muted:#5B6F66;
  --sv-danger:#C0392B; --sv-warn:#B7791F; --sv-ok:#0B7A55;
  --sv-radius:16px;
  --sv-s1:8px; --sv-s2:16px; --sv-s3:24px; --sv-s4:32px;
}
/* ---- layout frame ---- */
.block-container{ max-width:1120px; padding-top:clamp(12px,2vw,28px);
  padding-left:clamp(12px,3vw,32px); padding-right:clamp(12px,3vw,32px); }
/* ---- fluid type, no overlap ---- */
h1{ font-size:clamp(1.6rem,1.1rem + 2.4vw,2.6rem)!important; line-height:1.12!important;
  letter-spacing:-0.02em; overflow-wrap:break-word; }
h2{ font-size:clamp(1.25rem,1rem + 1.2vw,1.7rem)!important; line-height:1.2!important; }
h3{ font-size:clamp(1.05rem,0.95rem + 0.6vw,1.3rem)!important; }
p, li, label, .stMarkdown{ font-size:clamp(0.9rem,0.85rem + 0.3vw,1rem)!important;
  line-height:1.6; overflow-wrap:break-word; }
[data-testid="stWidgetLabel"] p{ white-space:normal!important; }
/* ---- top nav (st.navigation position=top) ---- */
[data-testid="stNavigation"]{ gap:4px; flex-wrap:wrap; }
[data-testid="stNavigation"] a{ border-radius:999px!important; padding:8px 14px!important;
  font-size:0.92rem!important; white-space:nowrap; }
[data-testid="stNavigation"] a[aria-current="page"]{ background:var(--sv-primary)!important;
  color:#fff!important; }
/* ---- cards ---- */
.sv-card{ background:var(--sv-card); border:1px solid var(--sv-border);
  border-radius:var(--sv-radius); padding:clamp(16px,2.5vw,24px);
  margin:0 0 var(--sv-s2) 0; box-shadow:0 1px 2px rgba(16,32,26,.05),
  0 8px 24px -12px rgba(11,122,85,.18); }
.sv-card h3{ margin-top:0; }
.sv-eyebrow{ display:inline-block; font-size:.75rem; font-weight:700;
  letter-spacing:.08em; text-transform:uppercase; color:var(--sv-primary);
  background:#E3F2EA; border-radius:999px; padding:4px 12px; margin-bottom:8px; }
.sv-muted{ color:var(--sv-muted); }
.sv-hero{ background:linear-gradient(135deg,#0B7A55 0%,#0E9F6E 55%,#34C38F 100%);
  color:#fff; border-radius:20px; padding:clamp(20px,4vw,40px);
  margin-bottom:var(--sv-s3); }
.sv-hero h1{ color:#fff!important; margin-bottom:8px; }
.sv-hero p{ color:#EAF7F0!important; max-width:60ch; }
.sv-kpi{ font-size:clamp(1.5rem,1.2rem + 1.6vw,2.1rem); font-weight:800;
  color:var(--sv-primary); line-height:1.1; }
.sv-grid{ display:flex; flex-wrap:wrap; gap:16px; }
.sv-grid > div{ flex:1 1 220px; min-width:min(100%,220px); }
/* ---- inputs: spacing + tap targets ---- */
[data-testid="stNumberInput"] input{ min-height:44px; font-size:1rem!important; }
[data-testid="stNumberInput"]{ margin-bottom:4px; }
.stForm{ border:1px solid var(--sv-border); border-radius:var(--sv-radius);
  padding:clamp(12px,2.5vw,24px); background:#fff; }
/* fix Streamlit columns overlapping on small screens */
@media (max-width:640px){
  [data-testid="column"]{ min-width:100%!important; flex:1 1 100%!important; }
  .sv-hero{ border-radius:14px; }
  [data-testid="stNavigation"]{ overflow-x:auto; flex-wrap:nowrap!important; }
}
@media (min-width:641px) and (max-width:1024px){
  [data-testid="column"]{ min-width:calc(50% - 8px)!important; }
}
[data-testid="stDataFrame"]{ border:1px solid var(--sv-border); border-radius:12px;
  overflow:hidden; }
/* progress bar */
[data-testid="stProgressBar"] div div{ background-color:var(--sv-primary); }
/* footer */
.sv-footer{ border-top:1px solid var(--sv-border); margin-top:var(--sv-s4);
  padding-top:var(--sv-s2); color:var(--sv-muted); font-size:.85rem; }
/* focus visibility */
a:focus-visible, button:focus-visible, input:focus-visible{
  outline:3px solid #0E9F6E; outline-offset:2px; }
@media (prefers-reduced-motion:reduce){ *{ animation:none!important;
  transition:none!important; } }
</style>
"""


def inject_css() -> None:
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def section_header(eyebrow: str, title: str, sub: str = "") -> None:
    st.markdown(
        f'<div><span class="sv-eyebrow">{eyebrow}</span>'
        f"<h2 style='margin:.25rem 0 .35rem'>{title}</h2>"
        + (f"<p class='sv-muted' style='margin-top:0'>{sub}</p>" if sub else "")
        + "</div>",
        unsafe_allow_html=True,
    )


def card(title: str, body: str, kpi: str = "") -> None:
    kpi_html = f"<div class='sv-kpi'>{kpi}</div>" if kpi else ""
    st.markdown(
        f"<div class='sv-card'><h3>{title}</h3>{kpi_html}<div>{body}</div></div>",
        unsafe_allow_html=True,
    )


def footer() -> None:
    st.markdown(
        "<div class='sv-footer'>"
        "🏥 <b>Sanjivani</b> · Diabetes risk screening aid · "
        "Screening tool only — not a diagnosis. Always consult a medical professional.<br>"
        "Bands: ADA Standards of Care · WHO BMI · Pima dataset codebook."
        "</div>",
        unsafe_allow_html=True,
    )
