"""Explainable phishing indicator detection."""
from __future__ import annotations
import re
from typing import Dict, List
from urllib.parse import urlparse
from preprocessing import extract_urls

URGENT_WORDS = {"urgent", "immediately", "warning", "suspended", "expire", "expired", "final", "limited", "verify now"}
CREDENTIAL_WORDS = {"password", "login", "credential", "account", "verify", "confirm", "security", "update"}
FINANCIAL_WORDS = {"payment", "invoice", "bank", "refund", "wire", "transaction", "billing"}
SUSPICIOUS_TLDS = (".ru", ".cn", ".tk", ".zip", ".click")
SHORTENERS = ("bit.ly", "tinyurl", "t.co", "goo.gl", "ow.ly")


def detect_indicators(subject: str, sender: str, body: str) -> Dict[str, object]:
    """Identify human-readable suspicious indicators for triage."""
    combined = f"{subject or ''} {sender or ''} {body or ''}".lower()
    urls = extract_urls(combined)
    matched_keywords: List[str] = []
    indicators: List[str] = []

    for word in sorted(URGENT_WORDS | CREDENTIAL_WORDS | FINANCIAL_WORDS):
        if word in combined:
            matched_keywords.append(word)

    if any(word in combined for word in URGENT_WORDS):
        indicators.append("Urgent or pressure-based language detected")
    if any(word in combined for word in CREDENTIAL_WORDS):
        indicators.append("Credential/account request detected")
    if any(word in combined for word in FINANCIAL_WORDS):
        indicators.append("Financial/payment-related language detected")
    if urls:
        indicators.append(f"{len(urls)} URL(s) detected")
    if any((urlparse(url if url.startswith(("http://", "https://")) else "http://" + url).netloc.lower() in SHORTENERS) for url in urls):
        indicators.append("Shortened URL detected")
    if any(url.endswith(SUSPICIOUS_TLDS) or any(tld in url for tld in SUSPICIOUS_TLDS) for url in urls):
        indicators.append("Suspicious top-level domain detected")
    if re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", combined):
        indicators.append("IP-address URL pattern detected")
    if sender and "@" not in sender:
        indicators.append("Sender format appears incomplete or suspicious")

    return {
        "indicators": indicators,
        "matched_keywords": matched_keywords,
        "url_count": len(urls),
        "indicator_count": len(indicators),
    }
