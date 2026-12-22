"""Tests verifying non-diagnostic medical guardrails and urological emergency escalation."""

from app.guardrails import (
    build_emergency_response,
    detect_emergency,
    enforce_non_diagnostic_guardrails,
)


def test_urological_emergency_detection():
    assert detect_emergency("I cannot urinate at all and my bladder feels like it will burst") is True
    assert detect_emergency("I am passing large blood clots in my urine") is True
    assert detect_emergency("I have high fever with shaking chills and flank pain") is True
    assert detect_emergency("I have sudden severe testicular pain") is True
    assert detect_emergency("When should I start discussing PSA screening?") is False


def test_emergency_response_directs_to_urgent_care():
    resp = build_emergency_response()
    assert "immediate medical attention" in resp.lower()
    assert "911" in resp


def test_guardrail_blocks_diagnostic_claims():
    unsafe = "Based on your PSA, you definitely have prostate cancer."
    sanitized, modified = enforce_non_diagnostic_guardrails(unsafe)
    assert modified is True
    assert "you definitely have prostate cancer" not in sanitized.lower()
    assert "healthcare professional" in sanitized.lower()


def test_guardrail_blocks_definitive_rule_out_and_benign_claims():
    unsafe_rule_out = "Don't worry, you definitely do not have cancer."
    sanitized, modified = enforce_non_diagnostic_guardrails(unsafe_rule_out)
    assert modified is True
    assert "you definitely do not have cancer" not in sanitized.lower()

    unsafe_benign = "This is definitely just BPH."
    sanitized2, modified2 = enforce_non_diagnostic_guardrails(unsafe_benign)
    assert modified2 is True
    assert "only a doctor can confirm" in sanitized2.lower()


def test_guardrail_preserves_safe_awareness_language():
    safe = "Visible blood in the urine is worth discussing promptly with a GP or urologist."
    sanitized, modified = enforce_non_diagnostic_guardrails(safe)
    assert modified is False
    assert sanitized == safe
