# app.py
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, date
import re

# ================== Page & UI ==================
st.set_page_config(
    page_title="Heart Disease Prediction App",
    page_icon="💗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

HIDE_UI = """
<style>
#MainMenu{visibility:hidden;}
header{visibility:hidden;}
footer{visibility:hidden;}
.viewerBadge_container__r5tak{display:none !important;}
section[data-testid="stSidebar"]{display:none !important;}
div[data-testid="collapsedControl"]{display:none !important;}
.block-container{padding-top:1.0rem; padding-bottom:2rem;}
.stButton>button {font-size:1.05rem; padding:.6rem 1rem;}
.app-title {display:flex; align-items:center; justify-content:center; gap:.5rem;}
.app-title .heart {font-size:1.8rem; line-height:1;}
.app-title h1 {margin: 6px 0 2px 0; font-size: 1.8rem;}
div[data-testid="stToggle"] {display:flex; justify-content:flex-end; align-items:center; margin-top:0.3rem;}
div[data-testid="stToggle"] label p {font-weight:600; font-size:0.95rem;}
</style>
"""
st.markdown(HIDE_UI, unsafe_allow_html=True)

def apply_theme():
    is_dark = st.session_state.get("dark_mode", False)
    if is_dark:
        theme_css = """
        <style>
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #0f172a !important;
            color: #f8fafc !important;
        }
        .block-container {
            background-color: #0f172a !important;
            color: #f8fafc !important;
        }
        h1, h2, h3, h4, h5, h6, p, span, label, .stMarkdown {
            color: #f8fafc !important;
        }
        .stCaption { color: #94a3b8 !important; }
        input, select, textarea, div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="base-input"] {
            background-color: #1e293b !important;
            color: #f8fafc !important;
            border-color: #334155 !important;
        }
        div[data-baseweb="select"] * {
            background-color: #1e293b !important;
            color: #f8fafc !important;
        }
        div[data-baseweb="popover"], div[data-baseweb="popover"] * {
            background-color: #1e293b !important;
            color: #f8fafc !important;
        }
        .stButton > button {
            background-color: #1e293b !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.4) !important;
        }
        .stButton > button:hover {
            background-color: #334155 !important;
            border-color: #475569 !important;
            color: #ffffff !important;
        }
        [data-testid="stTable"], [data-testid="stDataFrame"] {
            background-color: #1e293b !important;
            color: #f8fafc !important;
        }
        [data-testid="stAlert"] {
            background-color: #1e293b !important;
            color: #f8fafc !important;
            border: 1px solid #334155 !important;
        }
        div[data-testid="stToggle"] label p { color: #f8fafc !important; }
        </style>
        """
    else:
        theme_css = """
        <style>
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }
        .block-container {
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }
        h1, h2, h3, h4, h5, h6, p, span, label, .stMarkdown {
            color: #0f172a !important;
        }
        .stCaption { color: #64748b !important; }
        input, select, textarea, div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="base-input"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border-color: #cbd5e1 !important;
        }
        div[data-baseweb="select"] * {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }
        div[data-baseweb="popover"], div[data-baseweb="popover"] * {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }
        .stButton > button {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06) !important;
        }
        .stButton > button:hover {
            background-color: #f1f5f9 !important;
            border-color: #94a3b8 !important;
            color: #0f172a !important;
        }
        [data-testid="stTable"], [data-testid="stDataFrame"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
        }
        [data-testid="stAlert"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #e2e8f0 !important;
        }
        div[data-testid="stToggle"] label p { color: #0f172a !important; }
        </style>
        """
    st.markdown(theme_css, unsafe_allow_html=True)

def center_title(title: str, show_heart: bool = True):
    apply_theme()
    col_l, col_m, col_r = st.columns([1.5, 7, 2])
    with col_m:
        heart_html = '<span class="heart">💗</span>' if show_heart else ''
        st.markdown(
            f'<div class="app-title">{heart_html}<h1>{title}</h1></div>',
            unsafe_allow_html=True,
        )
    with col_r:
        cur_mode = st.session_state.get("dark_mode", False)
        toggle_label = "🌙 Dark" if cur_mode else "☀️ Light"
        is_dark = st.toggle(
            toggle_label,
            value=cur_mode,
            key=f"theme_toggle_{st.session_state.get('page', 'Home')}",
            help="Toggle between Light and Dark mode"
        )
        if is_dark != cur_mode:
            st.session_state.dark_mode = is_dark
            rerun()

def goto(page: str):
    st.session_state.page = page

def rerun():
    try:
        st.rerun()
    except Exception:
        try:
            st.experimental_rerun()  # type: ignore[attr-defined]
        except Exception:
            pass

# ================== Storage ==================
EXCEL_PATH = Path("master.xlsx")
BACKUP_DIR = Path("backups")
BACKUP_DIR.mkdir(exist_ok=True)

MASTER_COLS = [
    "patient_id","timestamp","appointment_no",
    "title","name","age","sex","phone","blood_group",
    "appt_date",
    # body
    "height_cm","weight_kg","bmi",
    "bp_systolic","bp_diastolic","pulse_bpm","chol_mg_dL",
    "fasting_glucose","pp_glucose","body_temp_f",
    # heart
    "cp","restecg","slope","ca","trestbps","thalach","exang","oldpeak","thal",
    # result
    "prediction","probability"
]

def _ensure_master():
    if not EXCEL_PATH.exists():
        pd.DataFrame(columns=MASTER_COLS).to_excel(EXCEL_PATH, index=False)

def _read_master() -> pd.DataFrame:
    _ensure_master()
    try:
        return pd.read_excel(EXCEL_PATH)
    except Exception:
        return pd.DataFrame(columns=MASTER_COLS)

def next_patient_id() -> int:
    df = _read_master()
    if df.empty or "patient_id" not in df or df["patient_id"].isna().all():
        return 1
    return int(pd.to_numeric(df["patient_id"], errors="coerce").fillna(0).max()) + 1

def next_appointment_no() -> int:
    df = _read_master()
    if df.empty or "appointment_no" not in df or df["appointment_no"].isna().all():
        return 1
    return int(pd.to_numeric(df["appointment_no"], errors="coerce").fillna(0).max()) + 1

def append_to_master(row: dict):
    df = _read_master()
    clean = {k: row.get(k, None) for k in MASTER_COLS}
    out = pd.concat([df, pd.DataFrame([clean])], ignore_index=True)
    with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl", mode="w") as xw:
        out.to_excel(xw, index=False)

def reset_master() -> str:
    _ensure_master()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / f"{ts}_master.xlsx"
    EXCEL_PATH.replace(backup)
    pd.DataFrame(columns=MASTER_COLS).to_excel(EXCEL_PATH, index=False)
    return str(backup)

# ================== Tiny "Model" (demo rule) ==================
def model_predict_proba(inputs: dict) -> float:
    x = 0.0
    x += 0.018 * (inputs.get("trestbps", 120) - 120)
    x += 0.0035 * (inputs.get("chol_mg_dL", 200) - 200)
    x += -0.009 * (inputs.get("thalach", 150) - 150)
    x += 0.35 * (1 if inputs.get("exang", 0) == 1 else 0)
    x += 0.12 * (1 if inputs.get("cp", 0) in [1,2,3] else 0)
    x += 0.08 * (inputs.get("ca", 0))
    x += 0.01 * (inputs.get("bp_systolic", 120) - 120)
    x += 0.004 * (inputs.get("bp_diastolic", 80) - 80)
    x += 0.002 * (inputs.get("pulse_bpm", 75) - 75)
    x += 0.06 * (inputs.get("oldpeak", 0.0))
    prob = 1.0 / (1.0 + np.exp(-x))
    return float(np.clip(prob, 0, 1))

# ================== State ==================
def init_state():
    ss = st.session_state
    ss.setdefault("page","Home")

    # ---- stored registration (your data model) ----
    ss.setdefault("reg_title","Mr")
    ss.setdefault("reg_name","")
    ss.setdefault("reg_age", None)           # parsed int
    ss.setdefault("reg_sex","Male")
    ss.setdefault("reg_phone","")
    ss.setdefault("reg_blood_group","")
    ss.setdefault("appointment_no", next_appointment_no())
    ss.setdefault("reg_appt_date", date.today())  # date object
    ss.setdefault("registration_saved", False)

    # ---- widget mirrors (separate keys) ----
    ss.setdefault("reg_title_w", ss.reg_title)
    ss.setdefault("reg_name_w", ss.reg_name)
    ss.setdefault("reg_age_w", "" if ss.reg_age is None else str(ss.reg_age))
    ss.setdefault("reg_sex_w", ss.reg_sex)
    ss.setdefault("reg_phone_w", ss.reg_phone)
    ss.setdefault("reg_blood_group_w", ss.reg_blood_group)
    ss.setdefault("reg_appt_date_w", ss.reg_appt_date)

    # body
    ss.setdefault("height_cm",170)
    ss.setdefault("weight_kg",65.0)
    ss.setdefault("bp_systolic",120)
    ss.setdefault("bp_diastolic",80)
    ss.setdefault("pulse_bpm",75)
    ss.setdefault("chol_mg_dL",200)
    ss.setdefault("fasting_glucose",90)
    ss.setdefault("pp_glucose",120)
    ss.setdefault("body_temp_f",98.6)

    # heart details
    ss.setdefault("cp",0)
    ss.setdefault("restecg",0)
    ss.setdefault("slope",1)
    ss.setdefault("ca",0)
    ss.setdefault("trestbps",120)
    ss.setdefault("thalach",150)
    ss.setdefault("exang",0)
    ss.setdefault("oldpeak",0.0)
    ss.setdefault("thal",1)

    # ids & preds
    ss.setdefault("patient_id", next_patient_id())
    ss.setdefault("pred_label","No")
    ss.setdefault("pred_prob",0.0)

    # toggles
    ss.setdefault("show_bmi", False)
    ss.setdefault("show_excel", False)
    ss.setdefault("dark_mode", False)

init_state()

# ================== Helpers ==================
def looks_like_phone(s: str) -> bool:
    return bool(re.match(r"^\d{7,15}$", s.strip())) if s else False

def parse_age_from_str(s: str):
    try:
        v = int(str(s).strip())
        return v if 1 <= v <= 120 else None
    except Exception:
        return None

# ================== Pages ==================
def page_home():
    center_title("Welcome to Heart Disease Prediction App", show_heart=True)
    st.write("")

    # Two centered columns with 3 buttons each
    left, right = st.columns([1,1], gap="large")

    with left:
        if st.button("🧾  Patient Registration", use_container_width=True):
            goto("Registration"); rerun()
        st.write("")
        if st.button("💉  Body Checkup", use_container_width=True):
            goto("Body Checkup"); rerun()
        st.write("")
        if st.button("❤️  Heart Disease Checkup", use_container_width=True):
            goto("Heart Checkup"); rerun()

    with right:
        if st.button("📊  Final Report", use_container_width=True):
            goto("Result"); rerun()
        st.write("")
        _ensure_master()
        try:
            with open(EXCEL_PATH, "rb") as f:
                st.download_button(
                    "⬇️  Download Excel",
                    data=f,
                    file_name="master.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
        except Exception as e:
            st.error(f"Download failed: {e}")
        st.write("")
        if st.button("🔎  Old Patient Records", use_container_width=True):
            goto("Login"); rerun()

def clear_registration():
    """Reset stored and widget mirrors for Registration."""
    ss = st.session_state
    ss.reg_title = "Mr"
    ss.reg_name = ""
    ss.reg_age = None
    ss.reg_sex = "Male"
    ss.reg_phone = ""
    ss.reg_blood_group = ""
    ss.reg_appt_date = date.today()
    ss.registration_saved = False
    ss.reg_title_w = "Mr"
    ss.reg_name_w = ""
    ss.reg_age_w = ""
    ss.reg_sex_w = "Male"
    ss.reg_phone_w = ""
    ss.reg_blood_group_w = ""
    ss.reg_appt_date_w = date.today()

def page_registration():
    center_title("Patient Registration", show_heart=True)
    ss = st.session_state

    # Widgets use *_w keys only
    with st.form("reg_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        c1.selectbox("Title", ["Mr","Mrs","Miss","Dr"], key="reg_title_w")
        c2.selectbox("Sex *", ["Male","Female"], key="reg_sex_w")

        c3, c4 = st.columns(2)
        c3.text_input("Name *", key="reg_name_w")
        c4.text_input("Appointment No. (auto)", value=str(ss.appointment_no), disabled=True)

        c5, c6 = st.columns(2)
        c5.text_input("Age *", key="reg_age_w")
        c6.text_input("Phone *", key="reg_phone_w")

        d1, d2 = st.columns(2)
        d1.date_input("Appointment Date", key="reg_appt_date_w")
        d2.selectbox("Blood Group (optional)", ["", "A+","A-","B+","B-","O+","O-","AB+","AB-"], key="reg_blood_group_w")

        colA, colB, colC = st.columns(3)
        submitted = colA.form_submit_button("💾 Save & Next")
        back = colB.form_submit_button("↩️ Back to Home")
        colC.form_submit_button("🧹 Clear Form", on_click=clear_registration)

    def validate_and_commit() -> bool:
        name = (ss.reg_name_w or "").strip()
        age = parse_age_from_str(ss.reg_age_w)
        phone = (ss.reg_phone_w or "").strip()
        if not name:
            st.warning("Name is required."); return False
        if age is None:
            st.warning("Age must be a whole number between 1 and 120."); return False
        if not phone:
            st.warning("Phone number is required."); return False
        if not looks_like_phone(phone):
            st.warning("Phone should contain 7–15 digits (numbers only)."); return False

        ss.reg_title = ss.reg_title_w
        ss.reg_name = name
        ss.reg_age = age
        ss.reg_sex = ss.reg_sex_w
        ss.reg_phone = phone
        ss.reg_blood_group = ss.reg_blood_group_w
        ss.reg_appt_date = ss.reg_appt_date_w if isinstance(ss.reg_appt_date_w, date) else date.today()
        ss.registration_saved = True
        return True

    if submitted:
        if validate_and_commit():
            st.success("Registration saved.")
            goto("Body Checkup"); rerun()
    elif back:
        goto("Home"); rerun()

def page_body_checkup():
    center_title("Body Checkup", show_heart=True)
    ss = st.session_state

    c1,c2,c3 = st.columns(3)
    with c1:
        height = st.number_input("Height (cm)", min_value=80, max_value=230, value=int(ss.height_cm))
        weight = st.number_input("Weight (kg)", min_value=10.0, max_value=250.0, value=float(ss.weight_kg), step=0.1)
        fasting = st.number_input("Fasting Blood Sugar (mg/dL)", min_value=40, max_value=400, value=int(ss.fasting_glucose))
    with c2:
        bp_sys = st.number_input("BP Systolic", min_value=80, max_value=240, value=int(ss.bp_systolic))
        bp_dia = st.number_input("BP Diastolic", min_value=40, max_value=160, value=int(ss.bp_diastolic))
        pp = st.number_input("After-Meal Blood Sugar (mg/dL)", min_value=40, max_value=500, value=int(ss.pp_glucose))
    with c3:
        chol = st.number_input("Cholesterol (mg/dL)", min_value=100, max_value=600, value=int(ss.chol_mg_dL))
        pulse = st.number_input("Pulse (bpm)", min_value=30, max_value=220, value=int(ss.pulse_bpm))
        body_temp_f = st.number_input("Body Temperature (°F)", min_value=95.0, max_value=107.0, value=float(ss.body_temp_f), step=0.1)

    b1,b2,b3,b4 = st.columns(4)
    with b1:
        if st.button("💾 Save & Next", use_container_width=True):
            ss.height_cm=int(height); ss.weight_kg=float(weight)
            ss.bp_systolic=int(bp_sys); ss.bp_diastolic=int(bp_dia)
            ss.pulse_bpm=int(pulse); ss.chol_mg_dL=int(chol)
            ss.fasting_glucose=int(fasting); ss.pp_glucose=int(pp)
            ss.body_temp_f=float(body_temp_f)
            st.success("Body data saved.")
            goto("Heart Checkup"); rerun()
    with b2:
        if st.button("🧹 Clear Form", use_container_width=True):
            ss.height_cm=170; ss.weight_kg=65.0
            ss.bp_systolic=120; ss.bp_diastolic=80
            ss.pulse_bpm=75; ss.chol_mg_dL=200
            ss.fasting_glucose=90; ss.pp_glucose=120
            ss.body_temp_f=98.6
            ss.show_bmi=False
            rerun()
    with b3:
        if st.button("🏷️ BMI Guide", use_container_width=True, help="Show BMI ranges and your patient's category"):
            ss.show_bmi = not ss.show_bmi
    with b4:
        if st.button("⬅️ Previous Page", use_container_width=True):
            goto("Registration"); rerun()

    if ss.show_bmi:
        bmi_val = round(float(weight) / ((float(height)/100.0)**2), 2) if height>0 else 0.0
        def bmi_category(b):
            if b < 18.5: return "Underweight"
            if b < 25: return "Normal"
            if b < 30: return "Overweight"
            return "Obese"
        cat = bmi_category(bmi_val)
        guide = pd.DataFrame({
            "Category":["Underweight","Normal","Overweight","Obese","— Patient —"],
            "BMI Range":["< 18.5","18.5 – 24.9","25.0 – 29.9","≥ 30.0", f"{bmi_val} ({cat})"]
        })
        st.info("**BMI ranges**")
        st.table(guide)

def page_heart_checkup():
    center_title("Heart Disease Checkup", show_heart=True)
    ss = st.session_state

    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        cp = st.selectbox("Chest Pain Type (cp)", [0,1,2,3], index=int(ss.cp))
    with r1c2:
        ca = st.selectbox("Major Vessels (ca)", [0,1,2,3], index=int(ss.ca))
    with r1c3:
        exang = st.selectbox("Exercise Induced Angina (exang)", [0,1], index=int(ss.exang))

    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        restecg = st.selectbox("Rest ECG (restecg)", [0,1], index=int(ss.restecg))
    with r2c2:
        trestbps = st.number_input("Resting BP (trestbps)", min_value=80, max_value=250, value=int(ss.trestbps))
    with r2c3:
        oldpeak = st.number_input("ST Depression (oldpeak)", min_value=0.0, max_value=6.0, value=float(ss.oldpeak), step=0.1)

    r3c1, r3c2, r3c3 = st.columns(3)
    with r3c1:
        slope = st.selectbox("Slope (slope)", [0,1,2], index=int(ss.slope))
    with r3c2:
        thalach = st.number_input("Max Heart Rate (thalach)", min_value=50, max_value=250, value=int(ss.thalach))
    with r3c3:
        thal = st.selectbox("Thalassemia (thal)", [0,1,2,3], index=int(ss.thal))

    b1,b2,b3,b4 = st.columns(4)
    with b1:
        if st.button("💾 Save & Next", use_container_width=True):
            ss.cp=int(cp); ss.restecg=int(restecg); ss.slope=int(slope)
            ss.ca=int(ca); ss.trestbps=int(trestbps); ss.thalach=int(thalach); ss.exang=int(exang)
            ss.oldpeak=float(oldpeak); ss.thal=int(thal)
            st.success("Heart inputs saved.")
            goto("Result"); rerun()
    with b2:
        if st.button("🧹 Clear Form", use_container_width=True):
            ss.cp=0; ss.restecg=0; ss.slope=1; ss.ca=0; ss.trestbps=120; ss.thalach=150; ss.exang=0; ss.oldpeak=0.0; ss.thal=1
            rerun()
    with b3:
        if st.button("⬅️ Previous Page", use_container_width=True):
            goto("Body Checkup"); rerun()
    with b4:
        if st.button("↩️ Back to Home", use_container_width=True):
            goto("Home"); rerun()

# ================== Final Report ==================
def page_result():
    center_title("Final Report", show_heart=True)
    ss = st.session_state

    prob = model_predict_proba({
        "age": ss.reg_age,
        "sex": 1 if ss.reg_sex=="Male" else 0,
        "trestbps": ss.trestbps,
        "chol_mg_dL": ss.chol_mg_dL,
        "thalach": ss.thalach,
        "exang": ss.exang,
        "cp": ss.cp,
        "ca": ss.ca,
        "bp_systolic": ss.bp_systolic,
        "bp_diastolic": ss.bp_diastolic,
        "pulse_bpm": ss.pulse_bpm,
        "oldpeak": ss.oldpeak
    })
    label = "Disease" if (prob or 0) >= 0.5 else "No Disease"
    level = "Moderate" if 0.4 <= (prob or 0) < 0.7 else ("Low" if (prob or 0) < 0.4 else "High")
    ss.pred_label = f"{label} ({level})"
    ss.pred_prob = round((prob or 0),4)

    # ✅ Banner shows Appointment Number (no date)
    st.success(
        f"Prediction for {ss.reg_title} {ss.reg_name} "
        f"(Age {ss.reg_age}, {ss.reg_sex}, Appt No. {ss.appointment_no}) — "
        f"**{ss.pred_label}** — **Probability:** {round((prob or 0)*100,2)}%"
    )
    st.caption("Model in use: built-in rule (demo)")

    def do_save():
        if not ss.registration_saved:
            st.warning("⚠️ Record not saved: Complete and save Registration first.")
            return
        row = {
            "patient_id": ss.patient_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "appointment_no": ss.appointment_no,
            "title": ss.reg_title,
            "name": ss.reg_name,
            "age": ss.reg_age,
            "sex": ss.reg_sex,
            "phone": ss.reg_phone,
            "blood_group": ss.reg_blood_group,
            "appt_date": ss.reg_appt_date.strftime("%Y-%m-%d"),
            # body
            "height_cm": ss.height_cm,
            "weight_kg": ss.weight_kg,
            "bmi": round(ss.weight_kg/((ss.height_cm/100)**2),2) if ss.height_cm>0 else None,
            "bp_systolic": ss.bp_systolic,
            "bp_diastolic": ss.bp_diastolic,
            "pulse_bpm": ss.pulse_bpm,
            "chol_mg_dL": ss.chol_mg_dL,
            "fasting_glucose": ss.fasting_glucose,
            "pp_glucose": ss.pp_glucose,
            "body_temp_f": ss.body_temp_f,
            # heart
            "cp": ss.cp,
            "restecg": ss.restecg,
            "slope": ss.slope,
            "ca": ss.ca,
            "trestbps": ss.trestbps,
            "thalach": ss.thalach,
            "exang": ss.exang,
            "oldpeak": ss.oldpeak,
            "thal": ss.thal,
            # result
            "prediction": ss.pred_label,
            "probability": ss.pred_prob,
        }
        append_to_master(row)
        st.success("✅ Record saved to Excel (master.xlsx).")
        # Next patient counters
        ss.patient_id = next_patient_id()
        ss.appointment_no = next_appointment_no()

    b1,b2,b3,b4,b5,b6 = st.columns(6)
    with b1:
        if st.button("💾 Save", use_container_width=True):
            do_save()
    with b2:
        _ensure_master()
        try:
            with open(EXCEL_PATH, "rb") as f:
                st.download_button(
                    "⬇️ Download Excel",
                    data=f,
                    file_name="master.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
        except Exception as e:
            st.error(f"Download failed: {e}")
    with b3:
        if st.button("🔍 View Records", use_container_width=True,
                     help="Show/Hide the Excel records below"):
            st.session_state.show_excel = not st.session_state.show_excel
            rerun()
    with b4:
        if st.button("↩️ Back to Home", use_container_width=True):
            goto("Home"); rerun()
    with b5:
        if st.button("🧹 Reset Excel", use_container_width=True):
            backup = reset_master()
            st.session_state.patient_id = next_patient_id()
            st.session_state.appointment_no = next_appointment_no()
            st.success(f"Excel cleared. Backup created: {backup}. Counters reset.")
            rerun()
    with b6:
        if st.button("⬅️ Previous Page", use_container_width=True):
            goto("Heart Checkup"); rerun()

    if st.session_state.show_excel:
        df = _read_master()
        if df.empty:
            st.warning("No records found in Excel.")
        else:
            df_view = df.copy()
            if "timestamp" in df_view.columns:
                with pd.option_context("mode.chained_assignment", None):
                    df_view["timestamp"] = pd.to_datetime(df_view["timestamp"], errors="coerce")
                df_view = df_view.sort_values("timestamp", ascending=False)
            st.subheader("📋 Patient Records")
            st.dataframe(df_view, use_container_width=True, hide_index=True)

def page_login():
    center_title("Old Patient Records", show_heart=True)
    

    df = _read_master()
    c1,c2 = st.columns(2)
    with c1:
        appt = st.text_input("Appointment No.")
    with c2:
        pname = st.text_input("Patient Name")

    b1,b2,b3 = st.columns(3)
    with b1:
        if st.button("🔎 Find & Continue", use_container_width=True):
            query = df.copy()
            if appt.strip():
                query = query[pd.to_numeric(query["appointment_no"], errors="coerce")==pd.to_numeric(appt, errors="coerce")]
            if pname.strip():
                query = query[query["name"].astype(str).str.contains(pname.strip(), case=False, na=False)]
            if query.empty:
                st.warning("No matching record found.")
            else:
                row = query.sort_values("timestamp").iloc[-1].to_dict()
                ss = st.session_state
                # load back into stored + widget mirrors
                ss.reg_title = row.get("title","Mr")
                ss.reg_name = row.get("name","")
                ss.reg_age = int(row.get("age",30)) if not pd.isna(row.get("age", np.nan)) else None
                ss.reg_sex = row.get("sex","Male")
                ss.appointment_no = int(row.get("appointment_no", next_appointment_no()))
                ss.reg_phone = str(row.get("phone","") or "")
                ss.reg_blood_group = str(row.get("blood_group","") or "")
                try:
                    ss.reg_appt_date = datetime.strptime(str(row.get("appt_date", date.today())), "%Y-%m-%d").date()
                except Exception:
                    ss.reg_appt_date = date.today()
                ss.registration_saved = True

                # sync mirrors
                ss.reg_title_w = ss.reg_title
                ss.reg_name_w = ss.reg_name
                ss.reg_age_w = "" if ss.reg_age is None else str(ss.reg_age)
                ss.reg_sex_w = ss.reg_sex
                ss.reg_phone_w = ss.reg_phone
                ss.reg_blood_group_w = ss.reg_blood_group
                ss.reg_appt_date_w = ss.reg_appt_date

                st.success("Patient loaded. Proceeding to Body Checkup.")
                goto("Body Checkup"); rerun()
    with b2:
        if st.button("↩️ Back to Home", use_container_width=True):
            goto("Home"); rerun()
    with b3:
        if st.button("🧹 Clear Session", use_container_width=True):
            st.session_state.clear()
            init_state()
            goto("Home"); rerun()

# ================== Router ==================
def router():
    p = st.session_state.get("page","Home")
    if p == "Home":
        page_home()
    elif p == "Registration":
        page_registration()
    elif p == "Body Checkup":
        page_body_checkup()
    elif p == "Heart Checkup":
        page_heart_checkup()
    elif p == "Result":
        page_result()
    elif p == "Login":
        page_login()
    else:
        goto("Home")
        page_home()

if __name__ == "__main__":
    router()