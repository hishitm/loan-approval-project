import React, { useState } from 'react'
import { Layout, Calculator, CheckCircle, XCircle, Info, ExternalLink } from 'lucide-react'

function App() {
    const [formData, setFormData] = useState({
        gender: 'Male',
        married: 'No',
        dependents: '0',
        education: 'Graduate',
        self_employed: 'No',
        applicant_income: 5000,
        coapplicant_income: 0,
        loan_amount: 120,
        loan_amount_term: 360,
        credit_history: 1,
        property_area: 'Urban'
    })

    const [result, setResult] = useState(null)
    const [loading, setLoading] = useState(false)

    const handleChange = (e) => {
        const { name, value } = e.target
        setFormData(prev => ({ ...prev, [name]: value }))
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })
            const data = await response.json()
            setResult(data)
        } catch (error) {
            console.error('Error fetching prediction:', error)
            alert('Failed to connect to the backend server.')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="app-container">
            <div className="sidebar">
                <div className="sidebar-header">
                    <Layout size={24} color="#5865f2" />
                    <span>Predictor</span>
                </div>
                <div style={{ color: 'var(--discord-text-muted)', fontSize: '0.9rem', padding: '0 8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px', cursor: 'pointer' }}>
                        <Calculator size={18} /> Loan Calculator
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px', cursor: 'pointer', fontWeight: 'bold', color: 'var(--discord-text)' }}>
                        <Info size={18} /> Analysis
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px', cursor: 'pointer' }}>
                        <ExternalLink size={18} /> Resources
                    </div>
                </div>
            </div>

            <main className="main-content">
                <div style={{ width: '100%', maxWidth: '600px', marginBottom: '24px' }}>
                    <h1 style={{ fontSize: '1.8rem', fontWeight: 'bold', marginBottom: '8px' }}>Loan Approval Prediction</h1>
                    <p style={{ color: 'var(--discord-text-muted)' }}>Fill in the details below to predict the likelihood of loan approval.</p>
                </div>

                <div className="card">
                    <form onSubmit={handleSubmit}>
                        <div className="grid-2">
                            <div className="form-group">
                                <label>Gender</label>
                                <select name="gender" value={formData.gender} onChange={handleChange}>
                                    <option>Male</option>
                                    <option>Female</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Married</label>
                                <select name="married" value={formData.married} onChange={handleChange}>
                                    <option>No</option>
                                    <option>Yes</option>
                                </select>
                            </div>
                        </div>

                        <div className="grid-2">
                            <div className="form-group">
                                <label>Dependents</label>
                                <select name="dependents" value={formData.dependents} onChange={handleChange}>
                                    <option>0</option>
                                    <option>1</option>
                                    <option>2</option>
                                    <option>3+</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Education</label>
                                <select name="education" value={formData.education} onChange={handleChange}>
                                    <option>Graduate</option>
                                    <option>Not Graduate</option>
                                </select>
                            </div>
                        </div>

                        <div className="grid-2">
                            <div className="form-group">
                                <label>Self Employed</label>
                                <select name="self_employed" value={formData.self_employed} onChange={handleChange}>
                                    <option>No</option>
                                    <option>Yes</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Credit History</label>
                                <select name="credit_history" value={formData.credit_history} onChange={handleChange}>
                                    <option value="1">Good</option>
                                    <option value="0">Bad</option>
                                </select>
                            </div>
                        </div>

                        <div className="grid-2">
                            <div className="form-group">
                                <label>Applicant Income ($)</label>
                                <input type="number" name="applicant_income" value={formData.applicant_income} onChange={handleChange} />
                            </div>
                            <div className="form-group">
                                <label>Coapplicant Income ($)</label>
                                <input type="number" name="coapplicant_income" value={formData.coapplicant_income} onChange={handleChange} />
                            </div>
                        </div>

                        <div className="grid-2">
                            <div className="form-group">
                                <label>Loan Amount ($k)</label>
                                <input type="number" name="loan_amount" value={formData.loan_amount} onChange={handleChange} />
                            </div>
                            <div className="form-group">
                                <label>Property Area</label>
                                <select name="property_area" value={formData.property_area} onChange={handleChange}>
                                    <option>Urban</option>
                                    <option>Semiurban</option>
                                    <option>Rural</option>
                                </select>
                            </div>
                        </div>

                        <button type="submit" className="btn btn-primary" disabled={loading}>
                            {loading ? 'Analyzing...' : 'Predict Approval Status'}
                        </button>
                    </form>
                </div>

                {result && (
                    <div className="card result-card">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                            {result.approved ? (
                                <CheckCircle size={40} className="status-approved" />
                            ) : (
                                <XCircle size={40} className="status-rejected" />
                            )}
                            <div>
                                <div className={`result-status ${result.approved ? 'status-approved' : 'status-rejected'}`}>
                                    {result.status}
                                </div>
                                <div style={{ color: 'var(--discord-text-muted)' }}>
                                    Confidence: {(result.probability * 100).toFixed(1)}%
                                </div>
                            </div>
                        </div>
                        <p style={{ marginTop: '16px', fontSize: '0.9rem' }}>
                            {result.approved
                                ? "Based on the provided information, the loan application is likely to be approved."
                                : "Based on the provided information, the loan application is likely to be rejected. Consider improving credit history or reducing loan amount."}
                        </p>
                    </div>
                )}
            </main>
        </div>
    )
}

export default App
