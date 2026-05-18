# Intelligent Phishing Email Detection and Awareness System

This is a working Unit 6 prototype for the MSIT 5910 capstone project. It integrates a Streamlit UI, backend prediction workflow, text preprocessing, TF-IDF feature extraction, Logistic Regression classification, rule-supported risk scoring, SQLite logging, unit tests, and deployment configuration.

## Project Structure

```text
phishing_capstone_app/
├── src/                  # Application source code
├── tests/                # PyTest unit tests
├── data/                 # SQLite logs and safe sample data
├── models/               # Saved ML model pipeline
├── docs/                 # Report artifacts
├── design/               # Diagrams/screenshots
├── requirements.txt      # Python dependencies
├── Dockerfile            # Container deployment
└── README.md             # Setup instructions
```

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run Tests

```bash
PYTHONPATH=. pytest -q
```

## Run CLI Demo

```bash
PYTHONPATH=. python -m src.cli_demo
```

## Run Web App

```bash
PYTHONPATH=. streamlit run src/app.py
```

## Deployment Choice

For Unit 6, Docker deployment is recommended because it improves reproducibility, isolates dependencies, and supports deployment to cloud or on-premise environments.

## Example Environment Variables

```bash
APP_ENV=development
DATABASE_URL=sqlite:///data/phishing_logs.db
MODEL_PATH=models/phishing_pipeline.joblib
```

## Recommended Git Milestones

- `v0.1-initial-development`
- `v0.2-testing-complete`
- `v0.3-integrated-prototype`
- `v1.0-unit6-submission`
