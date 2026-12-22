"""Unit tests for the deterministic Prostate & Urinary Symptom Awareness Rules Engine."""

from app.models import IntakeProfile, RiskTier, UrologyTopic
from app.risk_engine import evaluate_risk, extract_profile_signals, parse_age_from_text


def test_low_risk_routine_awareness():
    profile = IntakeProfile(age=52, symptoms_raw="No current symptoms")
    result = evaluate_risk(profile)
    assert result.tier == RiskTier.LOW
    assert result.recommend_doctor_visit is False
    assert any("psa" in rec.lower() for rec in result.screening_recommendations)


def test_moderate_risk_bph_luts_cluster():
    profile = IntakeProfile(age=58)
    extract_profile_signals(
        "I wake up often at night to pee and have a weak urine stream",
        profile,
    )
    result = evaluate_risk(profile)
    assert result.tier in (RiskTier.MODERATE, RiskTier.HIGH)
    assert result.recommend_doctor_visit is True
    assert UrologyTopic.BPH in result.relevant_topics
    assert any("ipss" in rec.lower() for rec in result.screening_recommendations)


def test_high_risk_visible_blood_in_urine():
    profile = IntakeProfile(age=55, symptoms_raw="I noticed blood in my urine this morning")
    result = evaluate_risk(profile)
    assert result.tier == RiskTier.HIGH
    assert result.urgent_evaluation_advised is True
    assert UrologyTopic.BLADDER_URINARY in result.relevant_topics


def test_earlier_psa_guidance_for_family_history_or_ancestry():
    profile = IntakeProfile(age=43)
    extract_profile_signals("My father had prostate cancer and I have African ancestry", profile)
    result = evaluate_risk(profile)
    assert UrologyTopic.PROSTATE in result.relevant_topics
    assert any("40–45" in rec or "earlier" in rec.lower() for rec in result.screening_recommendations)


def test_negated_symptoms_do_not_trigger_high_risk():
    profile = IntakeProfile(age=48)
    extract_profile_signals("I have no blood in urine and no bone pain", profile)
    result = evaluate_risk(profile, latest_text="No blood in urine and no bone pain")
    assert result.tier == RiskTier.LOW
    assert len(result.triggered_indicators) == 0


def test_parse_age():
    assert parse_age_from_text("I am 58 years old") == 58
    assert parse_age_from_text("12") is None
    assert parse_age_from_text("prefer not to say") is None


def test_ipss_moderate_and_severe_scoring():
    mod_profile = IntakeProfile(age=57)
    mod_res = evaluate_risk(mod_profile, latest_text="My IPSS score is 14/35 (Moderate)")
    assert mod_res.tier == RiskTier.MODERATE
    assert mod_res.recommend_doctor_visit is True
    assert UrologyTopic.BPH in mod_res.relevant_topics
    assert any("14/35" in ind for ind in mod_res.triggered_indicators)

    sev_profile = IntakeProfile(age=63)
    sev_res = evaluate_risk(sev_profile, latest_text="My IPSS score is 24/35 (Severe)")
    assert sev_res.tier == RiskTier.HIGH
    assert sev_res.urgent_evaluation_advised is True
    assert any("24/35" in ind for ind in sev_res.triggered_indicators)
