import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Registration", page_icon="🏠", layout="wide")

EXCEL_PATH = "patients.xlsx"   # single master file

def append_row(row: dict, path: str = EXCEL_PATH):
    df_row = pd.DataFrame([row])
    if os.path.exists(path):
        try:
            old = pd.read_excel(path)
        except Exception:
            old = pd.DataFrame()
        out = pd.concat([old, df_row], ignore_index=True)
    else:
        out = df_row
    out.to_excel(path, index=False)

st.markdown("<h1 style='text-align:center'>🏠 Registration</h1>", unsafe_allow_html=True)

reg = st.session_state.get("reg", {"name": "", "appt": "", "age": 30, "sex": "Male"})

# ▼▼▼ THE FORM (submit button INSIDE) ▼▼▼
with st.form("reg_form", clear_on_submit=False):
    name = st.text_input("Name", value=reg["name"])
    appt = st.text_input("Appointment No.", value=reg["appt"])
    age = st.number_input("Age", min_value=1, max_value=120, value=int(reg["age"]))
    sex = st.radio("Sex", ["Male", "Female"], index=0 if reg["sex"]=="Male" else 1, horizontal=True)

    save_next = st.form_submit_button("💾 Save & Next ➜", type="primary", use_container_width=True)
# ▲▲▲ END FORM ▲▲▲

if save_next:
    st.session_state["reg"] = {
        "name": name.strip(),
        "appt": appt.strip(),
        "age": int(age),
        "sex": sex
    }
    append_row(st.session_state["reg"])
    st.success("✅ Registration saved")
    try:
        st.switch_page("pages/2_Body_Checkup.py")
    except Exception:
        st.session_state.page = "Body Checkup"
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