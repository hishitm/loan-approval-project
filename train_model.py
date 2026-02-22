import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

def generate_and_train():
    np.random.seed(42)
    n_samples = 1000

    data = {
        'Gender': np.random.choice([0, 1], n_samples),
        'Married': np.random.choice([0, 1], n_samples),
        'Dependents': np.random.choice([0, 1, 2, 3], n_samples),
        'Education': np.random.choice([0, 1], n_samples, p=[0.2, 0.8]),
        'Self_Employed': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
        'ApplicantIncome': np.random.normal(5000, 2000, n_samples).clip(1500, 30000),
        'CoapplicantIncome': np.random.choice([0, np.random.normal(1500, 1000, 1)[0]], n_samples, p=[0.6, 0.4]).clip(0, 15000),
        'LoanAmount': np.random.normal(150, 80, n_samples).clip(10, 700),
        'Loan_Amount_Term': np.random.choice([120, 180, 240, 300, 360], n_samples, p=[0.05, 0.05, 0.1, 0.1, 0.7]),
        'Credit_History': np.random.choice([0, 1], n_samples, p=[0.2, 0.8]),
        'Property_Area': np.random.choice([0, 1, 2], n_samples)
    }

    df = pd.DataFrame(data)

    # Simple heuristic to make targets realistic:
    # 1. Credit History is the most important
    # 2. Income to Loan ratio matters
    # 3. Random noise for "realism"
    
    def determine_status(row):
        score = 0
        if row['Credit_History'] == 1: score += 70
        else: score -= 30
        
        income_ratio = (row['ApplicantIncome'] + row['CoapplicantIncome']) / (row['LoanAmount'] + 1)
        if income_ratio > 30: score += 20
        elif income_ratio > 15: score += 10
        
        if row['Education'] == 1: score += 5
        
        status = 1 if score + np.random.normal(0, 15) > 40 else 0
        return status

    df['Status'] = df.apply(determine_status, axis=1)

    print(f"Dataset generated. Approval rate: {df['Status'].mean():.2%}")

    X = df.drop('Status', axis=1)
    y = df['Status']

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)

    with open('loan_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("Model trained and saved as loan_model.pkl")

if __name__ == "__main__":
    generate_and_train()
