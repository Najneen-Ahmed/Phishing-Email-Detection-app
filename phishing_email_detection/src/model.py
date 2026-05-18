"""Machine learning model training and prediction."""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Tuple
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from preprocessing import clean_text

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "phishing_pipeline.joblib"

SAMPLE_DATA = [
    ("Verify your account immediately or your password will expire http://secure-login-alert.com", 1),
    ("Urgent: your bank account has been suspended. Confirm credentials now", 1),
    ("Final warning payment failed. Update billing information at bit.ly/pay-now", 1),
    ("Security alert: unusual login detected. Verify your password", 1),
    ("You won a refund. Click here to claim your reward", 1),
    ("Invoice overdue. Wire payment immediately to avoid account closure", 1),
    ("Your mailbox storage is full. Login to increase quota", 1),
    ("Confirm your payroll details before midnight", 1),
    ("Project meeting notes attached for tomorrow discussion", 0),
    ("Reminder: team meeting at 3 PM in conference room B", 0),
    ("Your course reading materials are available in the portal", 0),
    ("Monthly newsletter from the library with new resources", 0),
    ("Please review the attached report and share feedback", 0),
    ("Lunch schedule for Friday has been updated", 0),
    ("Welcome to the project repository. README has setup details", 0),
    ("Can we move our weekly meeting to Thursday morning", 0),
]


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2), min_df=1)),
        ("clf", LogisticRegression(max_iter=1200, C=0.85, class_weight="balanced", random_state=42)),
    ])


def train_model() -> Tuple[Pipeline, Dict[str, object]]:
    df = pd.DataFrame(SAMPLE_DATA, columns=["text", "label"])
    x_train, x_test, y_train, y_test = train_test_split(
        df["text"], df["label"], test_size=0.35, random_state=42, stratify=df["label"]
    )
    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    y_pred = pipeline.predict(x_test)
    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 3),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 3),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 3),
        "f1_score": round(f1_score(y_test, y_pred, zero_division=0), 3),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "test_size": len(y_test),
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    return pipeline, metrics


def load_or_train_model() -> Pipeline:
    try:
        if MODEL_PATH.exists():
            return joblib.load(MODEL_PATH)
    except Exception:
        # Retrain if a saved model from another environment cannot be loaded.
        pass
    pipeline, _ = train_model()
    return pipeline


def predict_email(subject: str, sender: str, body: str) -> Dict[str, object]:
    pipeline = load_or_train_model()
    text = f"{subject or ''} {sender or ''} {body or ''}"
    label = int(pipeline.predict([text])[0])
    if hasattr(pipeline.named_steps["clf"], "predict_proba"):
        probability = float(pipeline.predict_proba([text])[0][1])
    else:
        probability = 1.0 if label == 1 else 0.0
    return {
        "prediction": "Phishing" if label == 1 else "Legitimate",
        "phishing_probability": round(probability, 4),
    }
