"""Command-line demo for screenshots and validation."""
from __future__ import annotations
import time
from database import insert_log
from indicators import detect_indicators
from model import predict_email, train_model
from risk import calculate_risk


def analyze(subject: str, sender: str, body: str) -> dict:
    start = time.perf_counter()
    model_result = predict_email(subject, sender, body)
    indicator_result = detect_indicators(subject, sender, body)
    risk_result = calculate_risk(model_result["phishing_probability"], indicator_result["indicator_count"])
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    result = {
        "subject": subject,
        "sender": sender,
        **model_result,
        **risk_result,
        "indicators": indicator_result["indicators"],
        "matched_keywords": indicator_result["matched_keywords"],
        "latency_ms": latency_ms,
    }
    insert_log(result)
    return result


if __name__ == "__main__":
    _, metrics = train_model()
    print("MODEL METRICS:", metrics)
    examples = [
        ("Urgent verification required", "security@example-login.com", "Your account is suspended. Verify your password immediately at http://secure-login-alert.com"),
        ("Team meeting reminder", "manager@company.com", "Reminder that our weekly project meeting is tomorrow at 3 PM."),
    ]
    for subject, sender, body in examples:
        print("\nINPUT:", subject, sender, body)
        print("OUTPUT:", analyze(subject, sender, body))
