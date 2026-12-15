# UBIGOP — Unified Business Intelligence & Growth Optimization Platform

An interview-ready full-stack business intelligence platform. It lets users upload business CSVs, train **Scikit-learn Random Forest** classification or regression models, inspect feature importance, and run saved-model predictions through a modern dashboard.

## Stack

- Frontend: HTML, CSS, vanilla JavaScript, Chart.js
- Backend: Django / Python
- ML: Pandas, Scikit-learn Random Forest, Joblib
- Database: MongoDB (with a safe in-memory development fallback)
- Testing: Django tests and Cypress end-to-end specs
- Deployment: Docker and Docker Compose

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000`. A demo dataset appears automatically; it is deliberately not pre-trained, so train it via **ML Models** to demonstrate the full workflow. For durable local storage, run MongoDB and set `MONGO_URI` (Docker handles this for you).

## Run with Docker

```bash
docker compose up --build
```

Then visit `http://localhost:8000`. MongoDB is persisted in the named `mongo_data` volume.

## CSV format

Use a header row and include one column to predict, for example `marketing_spend,qualified_leads,customer_satisfaction,channel,growth_outcome`. Categorical data is one-hot encoded; missing values are imputed before model training.

## Test

```bash
python manage.py test
npx cypress run
```
"# UBIGOP" 
