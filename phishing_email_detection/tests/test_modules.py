from src.preprocessing import clean_text, extract_urls
from src.indicators import detect_indicators
from src.risk import calculate_risk
from src.model import predict_email, train_model


def test_clean_text_replaces_url():
    assert "URLTOKEN".lower() in clean_text("Click http://example.com now")


def test_extract_urls():
    assert extract_urls("Visit https://example.com/page") == ["https://example.com/page"]


def test_indicator_detects_urgent_credentials():
    result = detect_indicators("Urgent", "alert@test.com", "Verify your password now")
    assert result["indicator_count"] >= 2
    assert "password" in result["matched_keywords"]


def test_high_risk_score():
    result = calculate_risk(0.9, 4)
    assert result["risk_level"] == "High"
    assert result["risk_score"] >= 70


def test_low_risk_score():
    result = calculate_risk(0.1, 0)
    assert result["risk_level"] == "Low"


def test_model_trains_and_predicts():
    train_model()
    result = predict_email("Urgent verify", "bank-alert@test.com", "Verify your password immediately")
    assert result["prediction"] in {"Phishing", "Legitimate"}
    assert 0 <= result["phishing_probability"] <= 1
