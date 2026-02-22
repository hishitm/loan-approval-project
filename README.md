---
title: Loan Approval Predictor
emoji: 💰
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
---

# Loan Approval Predictor
A modern, Discord-inspired application for real-time loan approval prediction and risk analysis.

## Instructions
1) Input applicant details (income, credit score, loan amount, etc.)
2) Click "Predict Loan Approval"
3) See real-time prediction, confidence scores, and feature importance

![App Screenshot](screenshot.png)

## Overview
**Problem Description**: Automating the loan approval process by evaluating applicant details to minimize default risk and speed up decision-making for financial institutions.
**Dataset**: Traditional loan approval datasets containing financial metrics such as income, credit history, and loan terms.
**Algorithm Used**: Scikit-Learn Random Forest Classifier, chosen for its robustness and ability to handle non-linear relationships in financial data.
**Evaluation Metrics**: Evaluated using a **Confusion Matrix** to track True Positives (approved loans that perform well) and False Positives (approved loans that default). High precision is prioritized to minimize financial risk.
**Insight**: Balancing the dataset and tuning hyperparameters significantly reduced false approvals, highlighting the critical importance of credit history as a predictive feature.

## Links
- **Live Demo**: [https://huggingface.co/spaces/hishitm/loan-approval-predictor](https://huggingface.co/spaces/hishitm/loan-approval-predictor)
- **GitHub**: [https://github.com/hishitm/loan-approval-project](https://github.com/hishitm/loan-approval-project)

## Tech Stack
- **Frontend**: React (Vite)
- **Backend**: FastAPI
- **Model**: Scikit-learn (Random Forest)
- **Deployment**: Docker on Hugging Face Spaces

## Features
- Sleek, "Discordy" light-themed UI.
- Real-time loan approval prediction.
- Dynamic confidence scores.
