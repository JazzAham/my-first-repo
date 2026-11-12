import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Heart Disease Prediction Checkup", page_icon="❤️", layout="wide")
st.markdown("<h1 style='text-align:center'>❤️ Heart Disease Prediction Checkup</h1>", unsafe_allow_html=True)

# you should already have MODEL, FEATURE_ORDER in your app.py or imported here
# For demo, we guard access:
if "MODEL" not in st.session_state or "FEATURE_ORDER" not in st.session_state:
    st.info("Model not loaded – go back to Home and start again.")
else:
    MODEL = st.session_state["MODEL"]
    FEATURE_ORDER = st.session_state["FEATURE_ORDER"]

def make_feature_vector():
    merged = {}
    reg = st.session_state.get("reg", {})
    body = st.session_state.get("body", {})
    # minimal fields we always have:
    if "age" in reg: merged["age"] = reg["age"]
    if "sex" in reg: merged["sex"] = 1 if reg["sex"] == "Male" else 0
    merged.update(body)
    vec = [merged.get(col, 0) for col in FEATURE_ORDER]
    return np.array(vec, dtype=float).reshape(1, -1)

with st.form("predict_form"):
    predict_clicked = st.form_submit_button("🔮 Predict", type="primary", use_container_width=True)

if predict_clicked:
    x = make_feature_vector()
    pred_label = int(MODEL.predict(x)[0])
    proba = None
    if hasattr(MODEL, "predict_proba"):
        try:
            idx_one = list(MODEL.classes_).index(1)
            proba = float(MODEL.predict_proba(x)[0, idx_one])
        except Exception:
            proba = float(np.max(MODEL.predict_proba(x)))
    st.session_state["predict"] = {"label": pred_label, "proba": proba}
    st.success(f"Prediction: **{'Disease' if pred_label==1 else 'No Disease'}**"
               + (f" (prob={proba:.2%})" if proba is not None else ""))

c1, c2 = st.columns([1,1])
with c1:
    if st.button("↩ Back to Home", use_container_width=True):
        try:
            st.switch_page("app.py")
        except Exception:
            st.session_state.page = "Home"
            st.rerun()
with c2:
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.toast("Logged out.", icon="✅")
        try:
            st.switch_page("app.py")
        except Exception:
            st.rerun()