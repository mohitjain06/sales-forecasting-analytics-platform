# Sales Forecasting & Analytics Platform

An end-to-end Sales Forecasting and Analytics Platform built using Python, Pandas, Scikit-learn, Statsmodels, FastAPI and Streamlit.

## Project Overview

This platform analyzes historical e-commerce sales data, monitors business performance, studies customer purchasing behavior and generates monthly revenue forecasts.

**Historical Dataset Period:** 2023–2025

## Key Features

### 1. Executive Overview
- Total orders and net revenue
- Average and median order value
- Refund rate
- Repeat customer rate
- Year-over-year revenue analysis
- Monthly revenue trends
- Business performance insights

### 2. Revenue Analytics
- Revenue by country
- Revenue by acquisition channel
- Customer segment performance
- Revenue comparison and visualizations

### 3. Customer Analytics
- Customer overview
- One-time and repeat customers
- Purchase frequency
- Top customers by revenue
- RFM customer segmentation
- Customer revenue details

### 4. Advanced Customer Analytics
- Monthly customer acquisition
- Active customer trends
- Cohort retention analysis
- Historical customer lifetime revenue
- Customer churn-risk indicators
- Business intelligence insights

### 5. Revenue Forecasting
- Seasonal Naive forecasting
- ARIMA forecasting
- Forecast model comparison
- MAE, RMSE and MAPE evaluation
- Configurable forecast horizon

### 6. Report Export
- CSV export
- Formatted Excel export

## Technology Stack

- Python 3.12
- Pandas and NumPy
- Scikit-learn
- Statsmodels
- FastAPI
- Streamlit
- Plotly
- OpenPyXL
- Pytest

## Project Structure

```text
salesfolder/
├── app/
│   └── main.py
├── dashboard/
│   ├── app.py
│   ├── pages/
│   │   ├── overview.py
│   │   ├── revenue.py
│   │   └── advanced.py
│   └── utils/
│       └── helpers.py
├── data/
├── artifacts/
├── notebooks/
├── src/
│   ├── analytics/
│   ├── data/
│   ├── features/
│   └── models/
├── tests/
├── eda.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd salesfolder
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Place the dataset in the `data/` directory.

## Running the Application

### Start FastAPI

```bash
python -m uvicorn app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start Streamlit Dashboard

Open another terminal:

```bash
python -m streamlit run dashboard/app.py --server.port 8502
```

Dashboard:

http://localhost:8502

## Running Tests

```bash
python -m pytest tests/ -v
```

Previously verified test result:

- 16 tests passed
- 3 ARIMA convergence warnings

## Forecasting Methodology

The platform compares Seasonal Naive and ARIMA forecasting models using historical monthly revenue.

Evaluation metrics:

- MAE: Mean Absolute Error
- RMSE: Root Mean Squared Error
- MAPE: Mean Absolute Percentage Error

Seasonal Naive performed better on average MAE and MAPE in the current model comparison.

Forecasts are based on historical observations and should not be interpreted as guaranteed future revenue.

## Analytical Limitations

- Historical CLV represents observed customer net revenue, not profit or predicted lifetime value.
- Churn-risk categories are heuristic indicators based on days since last purchase.
- Cohort retention depends on the available observation period.
- Product-level profit and advertising ROAS cannot be calculated without cost and advertising spend data.
- Forecast accuracy may be affected by the limited historical monthly observations.

## Future Improvements

- Automated model retraining
- Forecast monitoring and actual-versus-predicted analysis
- Authentication and role-based access
- Database integration
- Cloud deployment
- Automated data pipeline

## Author

Mohit Jain

Sales Forecasting & Analytics Platform