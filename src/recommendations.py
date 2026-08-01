from __future__ import annotations


def recommended_action(segment: str, priority_tier: str, risk_tier: str, customer_value_score: float = 50.0, churn_risk_score: float = 50.0) -> str:
    """Return the transparent action label used by the Phase 6 decision layer."""
    if priority_tier == "Critical" and segment == "Champions":
        return "Personal retention outreach"
    if priority_tier == "Critical":
        return "Priority win-back offer"
    if priority_tier == "High" and segment == "At Risk":
        return "Targeted win-back campaign"
    if priority_tier == "High" and segment == "Champions":
        return "Premium loyalty incentive"
    if segment == "Promising" and priority_tier in {"High", "Medium"}:
        return "Cross-sell and loyalty nurture"
    if segment == "Low Engagement" and churn_risk_score >= 60:
        return "Low-cost re-engagement campaign"
    if customer_value_score >= 60 and priority_tier == "Medium":
        return "Targeted retention message"
    if priority_tier == "Medium":
        return "Standard lifecycle marketing"
    return "Monitor — no immediate intervention"
