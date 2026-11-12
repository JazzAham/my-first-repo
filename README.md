# 🫀 Heart Disease Prediction & Health Checkup System

A machine learning-powered healthcare web application built with **Streamlit** and **scikit-learn**. This system assists in assessing cardiovascular disease risk, managing patient registrations, conducting body health checkups, and generating detailed health reports.

---

## 🚀 Features

- **Patient Registration:** Seamless onboarding and identification of patient records.
- **Body Checkup:** General vitals and health indicator monitoring.
- **Heart Disease Prediction:** ML-based risk assessment using clinical indicators such as age, resting blood pressure, cholesterol, max heart rate, and ST depression.
- **Result & Final Report:** Consolidated diagnosis view with exportable summary records.
- **Data Persistence:** Automated tracking and record-keeping in Excel.

---

## 📁 Project Structure

```text
heart_app/
├── .streamlit/             # Streamlit configuration
├── pages/
│   ├── 1_Registration.py   # Patient Registration module
│   ├── 2_Body_Checkup.py   # General body checkup & vitals
│   ├── 3_HeartDiseaseCheckup.py # Heart disease risk prediction
│   ├── 4_Result.py         # Summary and test results
│   └── Final Report.py     # Final clinical report generator
├── app.py                  # Main application dashboard
├── train_model.py          # ML training pipeline script
├── fix_labels.py           # Dataset preprocessing helper
├── dataset_heart.csv       # Clinical dataset
├── dataset_heart_clean.csv # Preprocessed dataset
├── heart_model.pkl         # Trained Logistic Regression pipeline model
├── feature_order.pkl       # Feature alignment mapping
├── requirements.txt        # Python package dependencies
└── README.md               # Project documentation
```

---

## 🛠️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/JazzAham/my-first-repo.git
cd my-first-repo
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Streamlit Application
```bash
streamlit run app.py
```

The application will launch in your default web browser at `http://localhost:8501`.

---

## 🧠 Model Training

To retrain the machine learning model using the clean dataset:
```bash
python train_model.py
```

---

## 👨‍💻 Author
- **Jazz Aham** ([GitHub Profile](https://github.com/JazzAham))
