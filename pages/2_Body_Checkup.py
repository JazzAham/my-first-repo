import streamlit as st

st.set_page_config(page_title="Body Checkup", page_icon="🧪", layout="wide")
st.markdown("<h1 style='text-align:center'>🧪 Body Checkup</h1>", unsafe_allow_html=True)

body = st.session_state.get("body", {
    "cp": 0, "trestbps": 120, "chol": 240, "fbs": 0,
    "restecg": 0, "thalach": 150, "exang": 0, "oldpeak": 1.0,
    "slope": 1, "ca": 0, "thal": 2
})

# ▼▼▼ THE FORM ▼▼▼
with st.form("body_form", clear_on_submit=False):
    c1, c2, c3 = st.columns(3)
    with c1:
        body["cp"]       = st.selectbox("Chest Pain Type (cp)", [0,1,2,3], index=body["cp"])
        body["trestbps"] = st.number_input("Resting BP (trestbps)", 80, 220, body["trestbps"])
        body["chol"]     = st.number_input("Cholesterol (chol)", 100, 650, body["chol"])
        body["fbs"]      = st.selectbox("Fasting BS > 120 mg/dl (fbs)", [0,1], index=body["fbs"])
    with c2:
        body["restecg"]  = st.selectbox("Rest ECG (restecg)", [0,1,2], index=body["restecg"])
        body["thalach"]  = st.number_input("Max Heart Rate (thalach)", 60, 250, body["thalach"])
        body["exang"]    = st.selectbox("Exercise Induced Angina (exang)", [0,1], index=body["exang"])
        body["oldpeak"]  = float(st.number_input("ST Depression (oldpeak)", 0.0, 8.0, body["oldpeak"], step=0.1))
    with c3:
        body["slope"]    = st.selectbox("Slope (slope)", [0,1,2], index=body["slope"])
        body["ca"]       = st.selectbox("Major Vessels (ca)", [0,1,2,3,4], index=body["ca"])
        body["thal"]     = st.selectbox("Thal (thal)", [0,1,2,3], index=body["thal"])

    save_next = st.form_submit_button("💾 Save & Next ➜", type="primary", use_container_width=True)
# ▲▲▲ END FORM ▲▲▲

if save_next:
    st.session_state["body"] = body
    st.success("✅ Body checkup saved")
    try:
        st.switch_page("pages/3_HeartDiseaseCheckup.py")
    except Exception:
        st.session_state.page = "Heart Prediction Checkup"
        st.rerun()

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