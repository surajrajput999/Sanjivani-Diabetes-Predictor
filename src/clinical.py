"""Authentic clinical reference ranges (ADA / WHO / Pima dataset facts).

Sources encoded as constants so every number shown in the UI traces back here:
- Pima Indians Diabetes Dataset: women 21+, Glucose = 2-hr plasma OGTT (mg/dL),
  BloodPressure = diastolic (mm Hg), DPF range 0.078-2.42 in the source data.
- ADA Standards of Care: 2-hr OGTT <140 normal, 140-199 prediabetes, >=200 diabetes;
  fasting <100 / 100-125 / >=126; BP target <120/80, diastolic <80; BMI cutoffs
  18.5 / 25 / 30 (WHO).
- Insulin / skinfold: typical laboratory reference intervals, flagged as
  approximate and assay-dependent — never presented as diagnostic cutoffs.
"""

from __future__ import annotations

FIELD_SPECS: dict[str, dict] = {
    "Pregnancies": {
        "label": "Pregnancies",
        "unit": "count",
        "min": 0,
        "max": 20,
        "default": 1,
        "step": 1,
        "help": "Number of pregnancies. Pima cohort: 0–17 observed; 0 is valid.",
        "ref": "Pima range 0–17 · higher parity associates with higher prior risk",
        "zero_allowed": True,
    },
    "Glucose": {
        "label": "Glucose (2-hr OGTT)",
        "unit": "mg/dL",
        "min": 40,
        "max": 300,
        "default": 110,
        "step": 1,
        "help": "2-hour plasma glucose after oral glucose load.",
        "ref": "ADA 2-hr OGTT: <140 normal · 140–199 prediabetes · ≥200 diabetes",
        "zero_allowed": False,
    },
    "BloodPressure": {
        "label": "Diastolic BP",
        "unit": "mm Hg",
        "min": 30,
        "max": 130,
        "default": 72,
        "step": 1,
        "help": "Diastolic (resting) blood pressure.",
        "ref": "Target <80 diastolic (ADA) · <120/80 normal (AHA)",
        "zero_allowed": False,
    },
    "SkinThickness": {
        "label": "Triceps skinfold",
        "unit": "mm",
        "min": 5,
        "max": 80,
        "default": 22,
        "step": 1,
        "help": "Triceps skinfold thickness. Assay/operator dependent.",
        "ref": "Typical adult 10–40 mm · 0 in Pima means missing, not 0 mm",
        "zero_allowed": False,
    },
    "Insulin": {
        "label": "2-hr serum insulin",
        "unit": "µU/mL",
        "min": 5,
        "max": 600,
        "default": 60,
        "step": 1,
        "help": "2-hour serum insulin. Wide assay variation.",
        "ref": "Typical fasting 5–25 · 0 in Pima means missing, not 0 µU/mL",
        "zero_allowed": False,
    },
    "BMI": {
        "label": "Body Mass Index",
        "unit": "kg/m²",
        "min": 12.0,
        "max": 70.0,
        "default": 24.0,
        "step": 0.1,
        "help": "Weight(kg) ÷ height(m)².",
        "ref": "WHO: <18.5 under · 18.5–24.9 normal · 25–29.9 over · ≥30 obese",
        "zero_allowed": False,
    },
    "DiabetesPedigreeFunction": {
        "label": "Diabetes pedigree",
        "unit": "score",
        "min": 0.078,
        "max": 2.42,
        "default": 0.35,
        "step": 0.001,
        "help": "Family-history likelihood score from the Pima definition.",
        "ref": "Pima observed 0.078–2.42 · median ≈0.37 · higher = stronger history",
        "zero_allowed": True,
    },
    "Age": {
        "label": "Age",
        "unit": "years",
        "min": 10,
        "max": 100,
        "default": 33,
        "step": 1,
        "help": "Age in years. Model trained on adults 21+.",
        "ref": "Pima cohort 21+ · <21 is out-of-distribution: result less reliable",
        "zero_allowed": False,
    },
}

ORDER = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]


def validate(values: dict[str, float]) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors block prediction; warnings don't."""
    errors: list[str] = []
    warnings: list[str] = []
    for key in ORDER:
        spec = FIELD_SPECS[key]
        v = values.get(key)
        if v is None:
            errors.append(f"{spec['label']}: value is missing.")
            continue
        if not spec["zero_allowed"] and float(v) <= 0:
            errors.append(
                f"{spec['label']}: {v:g} is not physiological — "
                "0 in the source data meant *missing*. Enter a measured value."
            )
        if float(v) < spec["min"] or float(v) > spec["max"]:
            errors.append(
                f"{spec['label']}: {v:g} is outside the accepted range "
                f"({spec['min']:g}–{spec['max']:g} {spec['unit']})."
            )
    age = float(values.get("Age", 0))
    if 10 <= age < 21:
        warnings.append(
            "Age under 21 is outside the training cohort (21+). "
            "Treat the score as less reliable."
        )
    g = float(values.get("Glucose", 0))
    if g >= 200:
        warnings.append("Glucose ≥200 mg/dL meets the ADA 2-hr diabetes threshold — seek clinical testing promptly.")
    elif 140 <= g < 200:
        warnings.append("Glucose 140–199 mg/dL is the ADA prediabetes band for 2-hr OGTT.")
    bmi = float(values.get("BMI", 0))
    if bmi >= 30:
        warnings.append("BMI ≥30 is the WHO obesity range — a modifiable risk driver.")
    return errors, warnings


def band(key: str, value: float) -> str:
    """Short reference band label for a value."""
    if key == "Glucose":
        if value < 140:
            return "Normal (<140)"
        if value < 200:
            return "Prediabetes (140–199)"
        return "Diabetes range (≥200)"
    if key == "BMI":
        if value < 18.5:
            return "Underweight"
        if value < 25:
            return "Normal"
        if value < 30:
            return "Overweight"
        return "Obese"
    if key == "BloodPressure":
        if value < 60:
            return "Low"
        if value <= 80:
            return "Target (≤80)"
        return "Above target (>80)"
    if key == "Age":
        return "Adult 21+" if value >= 21 else "Under 21 (OOD)"
    return "—"


SOURCES = (
    "Reference bands: ADA Standards of Care (2-hr OGTT / fasting glucose, BP targets), "
    "WHO BMI cutoffs, and Pima Indians Diabetes Dataset codebook facts (DPF 0.078–2.42, "
    "0 = missing for Glucose/BP/Skin/Insulin/BMI). Insulin & skinfold intervals are "
    "typical lab ranges and assay-dependent."
)
