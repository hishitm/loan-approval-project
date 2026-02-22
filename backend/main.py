from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Loan Approval Predictor")

# Serve static files from 'static' directory
if os.path.exists("static"):
    app.mount("/", StaticFiles(directory="static", html=True), name="static")

# Mock Model Data & Training (for demonstration, in a real scenario you'd load a pre-trained model)
MODEL_PATH = "loan_model.pkl"

class LoanApplication(BaseModel):
    gender: str
    married: str
    dependents: str
    education: str
    self_employed: str
    applicant_income: float
    coapplicant_income: float
    loan_amount: float
    loan_amount_term: float
    credit_history: float
    property_area: str

def train_mock_model():
    # Simple dummy data for training
    data = {
        'Gender': [1, 1, 1, 0, 1],
        'Married': [0, 1, 1, 1, 0],
        'Dependents': [0, 1, 2, 0, 0],
        'Education': [1, 1, 1, 1, 0],
        'Self_Employed': [0, 0, 0, 0, 0],
        'ApplicantIncome': [5000, 6000, 4500, 3000, 2000],
        'CoapplicantIncome': [0, 1500, 0, 2000, 0],
        'LoanAmount': [120, 150, 100, 80, 50],
        'Loan_Amount_Term': [360, 360, 360, 360, 360],
        'Credit_History': [1, 1, 1, 0, 1],
        'Property_Area': [2, 1, 2, 0, 1],
        'Status': [1, 1, 1, 0, 0]
    }
    df = pd.DataFrame(data)
    X = df.drop('Status', axis=1)
    y = df['Status']
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    print("Model trained and saved.")

if not os.path.exists(MODEL_PATH):
    train_mock_model()

# Load the model
with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

def preprocess_input(app: LoanApplication):
    # Mapping categorical to numerical (simplified)
    gender = 1 if app.gender.lower() == "male" else 0
    married = 1 if app.married.lower() == "yes" else 0
    
    try:
        dependents = int(app.dependents.replace('+', ''))
    except:
        dependents = 0
        
    education = 1 if app.education.lower() == "graduate" else 0
    self_employed = 1 if app.self_employed.lower() == "yes" else 0
    
    property_map = {"urban": 2, "semiurban": 1, "rural": 0}
    property_area = property_map.get(app.property_area.lower(), 1)
    
    return [
        gender, married, dependents, education, self_employed,
        app.applicant_income, app.coapplicant_income, app.loan_amount,
        app.loan_amount_term, app.credit_history, property_area
    ]

@app.get("/")
async def root():
    return {"message": "Loan Approval Predictor API is running!"}

@app.post("/predict")
async def predict_loan(application: LoanApplication):
    features = preprocess_input(application)
    prediction = model.predict([features])[0]
    probability = model.predict_proba([features])[0][1]
    
    return {
        "approved": bool(prediction),
        "probability": float(probability),
        "status": "Approved" if prediction == 1 else "Rejected"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
