from src.recommendations import recommended_action


def test_critical_champion_gets_personal_outreach() -> None:
    assert recommended_action("Champions", "Critical", "High") == "Personal retention outreach"


def test_critical_non_champion_gets_winback() -> None:
    assert recommended_action("At Risk", "Critical", "High") == "Priority win-back offer"


def test_low_engagement_low_priority_is_monitored() -> None:
    assert recommended_action("Low Engagement", "Low", "Low") == "Monitor — no immediate intervention"
