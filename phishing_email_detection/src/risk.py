"""Risk scoring logic for phishing triage."""
from __future__ import annotations
from typing import Dict


def calculate_risk(phishing_probability: float, indicator_count: int) -> Dict[str, object]:
    """Convert model probability and indicators into a 0-100 risk score."""
    probability_component = max(0.0, min(1.0, phishing_probability)) * 70
    indicator_component = min(indicator_count, 6) * 5
    score = round(min(100, probability_component + indicator_component), 2)

    if score >= 55:
        level = "High"
        action = "Do not click links or provide credentials. Escalate to IT/security review."
    elif score >= 40:
        level = "Medium"
        action = "Review carefully before responding. Verify sender through a trusted channel."
    else:
        level = "Low"
        action = "Likely safe, but continue applying normal email security awareness."

    return {"risk_score": score, "risk_level": level, "recommended_action": action}
