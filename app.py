import streamlit as st
import pickle
import numpy as np
import pandas as pd
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message="X does not have valid feature names")
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")

MODEL_PATH = Path(__file__).parent / "diabetes_model.sav"

FEATURE_NAMES = [
    "Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
    "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"
]

st.set_page_config(page_title="Sanjivani", page_icon="🏥", layout="centered")
st.title("🏥 Sanjivani: Diabetes Risk Predictor")
st.markdown("---")

@st.cache_resource
def load_model():
    if not MODEL_PATH.exists():
        st.error(f"Model file not found at: {MODEL_PATH}")
        st.stop()
    try:
        model = pickle.load(open(MODEL_PATH, "rb"))
        return model
    except Exception as e:
        st.error(f"Failed to load model: {e}")
        st.stop()

model = load_model()

MODEL_NAME = type(model).__name__
try:
    COEF = model.coef_[0]
    INTERCEPT = model.intercept_[0]
    HAS_COEF = True
except AttributeError:
    COEF = None
    INTERCEPT = None
    HAS_COEF = False

with st.expander("ℹ️ About the Model"):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Algorithm:** `{MODEL_NAME}`")
        st.markdown(f"**Features:** {model.n_features_in_}")
        st.markdown(f"**Classes:** {model.classes_.tolist()}")
    with col2:
        st.markdown(f"**Intercept:** `{INTERCEPT:.4f}`" if INTERCEPT is not None else "**Intercept:** N/A")
        st.markdown(f"**Trained with:** scikit-learn")

    if HAS_COEF:
        st.markdown("**Feature Coefficients (importance):**")
        sorted_idx = np.argsort(np.abs(COEF))[::-1]
        for i in sorted_idx:
            direction = "🔺 Positive" if COEF[i] > 0 else "🔻 Negative"
            st.markdown(f"- `{FEATURE_NAMES[i]}`: **{COEF[i]:+.4f}** ({direction})")

st.markdown("---")
st.write("This AI model predicts the likelihood of diabetes based on laboratory metrics. Enter the details below:")

col1, col2 = st.columns(2)

with col1:
    pregnancies = st.number_input("Pregnancies Count", min_value=0, max_value=20, value=0, help="Number of times pregnant")
    glucose = st.number_input("Glucose Level (mg/dL)", min_value=0, max_value=200, value=120, help="Plasma glucose concentration")
    bp = st.number_input("Blood Pressure (mm Hg)", min_value=0, max_value=150, value=70, help="Diastolic blood pressure")
    skin = st.number_input("Skin Thickness (mm)", min_value=0, max_value=100, value=20, help="Triceps skinfold thickness")

with col2:
    insulin = st.number_input("Insulin Level (mu U/ml)", min_value=0, max_value=900, value=80, help="2-Hour serum insulin")
    bmi = st.number_input("BMI Value (kg/m²)", min_value=0.0, max_value=70.0, value=25.0, help="Body Mass Index")
    dpf = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=2.5, value=0.5, format="%.3f", help="Genetic risk score")
    age = st.number_input("Age of the Person", min_value=0, max_value=120, value=30, help="Age in years")

st.markdown("---")

if st.button("Predict Diabetes Risk", use_container_width=True, type="primary"):
    input_df = pd.DataFrame([[pregnancies, glucose, bp, skin, insulin, bmi, dpf, age]],
                            columns=FEATURE_NAMES)

    try:
        prediction = model.predict(input_df)[0]
        probability = model.predict_proba(input_df)[0]
    except Exception as e:
        st.error(f"Prediction failed: {e}")
        st.stop()

    confidence = probability[prediction] * 100
    risk_level = probability[1] * 100

    st.markdown("### 📊 Prediction Result")

    cols = st.columns([1, 2, 1])
    with cols[1]:
        if prediction == 1:
            st.error(f"⚠️ **High Risk** — {confidence:.1f}% confidence")
        else:
            st.success(f"✅ **Low Risk** — {confidence:.1f}% confidence")

    st.progress(int(risk_level), text=f"Diabetes Risk: {risk_level:.1f}%")

    st.markdown("**Feature Contributions:**")
    if HAS_COEF:
        contributions = {}
        for name, coef, val in zip(FEATURE_NAMES, COEF, input_df.values[0]):
            contributions[name] = coef * val
        sorted_contrib = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)

        contrib_df = pd.DataFrame([
            {"Feature": name, "Contribution": contrib}
            for name, contrib in sorted_contrib
        ])
        contrib_df["Impact"] = contrib_df["Contribution"].apply(
            lambda x: "🔴 Increases Risk" if x > 0 else "🟢 Decreases Risk"
        )
        contrib_df["Contribution"] = contrib_df["Contribution"].map("{:+.2f}".format)
        st.dataframe(contrib_df, hide_index=True, use_container_width=True)

    st.caption("⚠️ This is a screening tool only. Always consult a medical professional for diagnosis.")
