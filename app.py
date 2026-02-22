from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import logging
import sklearn

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("loan-predictor")
logger.info(f"Starting app with scikit-learn version: {sklearn.__version__}")

app = FastAPI(title="Professional Loan Eligibility Calculator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "loan_model.pkl"

class LoanApplication(BaseModel):
    # Personal Details
    name: str = "Applicant"
    age: int = 30
    gender: str = "Male"
    married: str = "Yes"
    dependents: str = "0"
    education: str = "Graduate"
    employment_type: str = "Salaried"
    
    # Financial Details
    monthly_income: float
    existing_emi: float = 0
    loan_amount: float
    loan_term_years: int
    cibil_score: int = 750
    property_area: str = "Urban"

# Load model logic
if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
else:
    # Minimal fallback training if model missing
    data = {
        'Gender': [1, 1, 0, 1],
        'Married': [1, 0, 1, 1],
        'Dependents': [0, 1, 0, 2],
        'Education': [1, 1, 1, 0],
        'Self_Employed': [0, 0, 0, 1],
        'ApplicantIncome': [5000, 3000, 8000, 2000],
        'CoapplicantIncome': [0, 0, 2000, 0],
        'LoanAmount': [100, 50, 200, 300],
        'Loan_Amount_Term': [360, 360, 360, 360],
        'Credit_History': [1, 1, 1, 0],
        'Property_Area': [1, 0, 2, 1],
        'Status': [1, 1, 1, 0]
    }
    df = pd.DataFrame(data)
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(df.drop('Status', axis=1), df['Status'])

def map_inputs_to_model(app: LoanApplication):
    # Mapping Moneycontrol-style inputs to Kaggle-style model features
    gender = 1 if app.gender.lower() == "male" else 0
    married = 1 if app.married.lower() == "yes" else 0
    try: dependents = int(app.dependents.replace('+', ''))
    except: dependents = 0
    education = 1 if app.education.lower() == "graduate" else 0
    self_employed = 1 if app.employment_type.lower() == "self employed" else 0
    
    # ApplicantIncome: We treat monthly income as the primary
    # CoapplicantIncome: We'll assume any existing EMI subtracted from income is handled by logic, 
    # but for features, we use raw income.
    applicant_income = app.monthly_income 
    coapplicant_income = 0 # Simplify mapping
    
    loan_amount = app.loan_amount / 1000 # Dataset usually in thousands
    loan_term = app.loan_term_years * 12
    
    # Credit History: Map CIBIL to 0/1
    credit_history = 1 if app.cibil_score >= 650 else 0
    
    property_map = {"urban": 2, "semiurban": 1, "rural": 0}
    property_area = property_map.get(app.property_area.lower(), 1)
    
    return [gender, married, dependents, education, self_employed, applicant_income, coapplicant_income, loan_amount, loan_term, credit_history, property_area]

@app.post("/predict")
async def predict_loan(application: LoanApplication):
    logger.info(f"Processing application for: {application.name}")
    try:
        features = map_inputs_to_model(application)
        
        # ML Prediction (Approval)
        prediction = model.predict([features])[0]
        probability = model.predict_proba([features])[0][1]
        
        # Heuristic Eligibility Check (Moneycontrol style)
        # FOIR (Fixed Obligation to Income Ratio) usually 50%
        net_income = application.monthly_income - application.existing_emi
        max_emi = net_income * 0.5
        
        # Approx EMI per lakh (10% int, 20 yr) = 965
        eligible_amount_lakhs = max(0, max_emi / 965)
        eligible_amount = round(eligible_amount_lakhs * 100000, 2)
        final_max_emi = max(0, round(max_emi, 2))
        
        logger.info(f"Prediction: {prediction}, Eligibility: {eligible_amount} INR")
        
        return {
            "approved": bool(prediction),
            "probability": float(probability),
            "status": "Approved" if prediction == 1 else "Rejected",
            "eligible_amount": float(eligible_amount),
            "max_emi": float(final_max_emi)
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok", "model_version": "v2.0_synthetic_1k"}

@app.get("/")
def serve_index():
    if os.path.exists("static/index.html"):
        return FileResponse(
            "static/index.html", 
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )
    return {"message": "API Running."}

# Mount static files correctly
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/{path_name:path}")
def catch_all(path_name: str):
    # Try serving from static first
    file_path = os.path.join("static", path_name)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
    # Default to index for SPA behavior
    if os.path.exists("static/index.html"):
        return FileResponse(
            "static/index.html",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )
    return {"error": "Not found"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
