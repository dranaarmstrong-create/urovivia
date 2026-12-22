"""Deterministic Prostate & Urinary Symptom Awareness & Medical Rules Engine.

Evaluates structured user responses (age, family/genetic history, prior PSA/urinary history,
lifestyle factors, and reported symptoms) and converts them into transparent,
non-diagnostic awareness guidance signals (Low / Moderate / High).
"""

import re
from typing import List, Set, Tuple

from app.i18n import get_translation
from app.models import IntakeProfile, RiskAssessment, RiskTier, UrologyTopic


# High-priority symptoms (English + multilingual keywords) that warrant prompt clinical evaluation
HIGH_PRIORITY_SYMPTOMS: List[Tuple[str, str, UrologyTopic]] = [
    (
        r"(blood\s+in\s+(my\s+)?urine|bloody\s+urine|pink\s+urine|red\s+urine|hematuria|haematuria|peeing\s+blood|sangre\s+en\s+la\s+orina|sang\s+dans\s+les\s+urines|sangue\s+na\s+urina|sangue\s+nelle\s+urine|blut\s+im\s+urin|krv\s+u\s+mokrac[ií]|krv\s+u\s+urinu|دم\s+في\s+البول|血尿|पेशाब\s+में\s+खून|α[ιί]μα\s+στα\s+ο[υύ]ρα|idrarda\s+kan|پیشاب\s+میں\s+خون|darah\s+dalam\s+urin|кровь\s+в\s+моче|damu\s+kwenye\s+mkojo)",
        "Visible blood in urine (hematuria)",
        UrologyTopic.BLADDER_URINARY,
    ),
    (
        r"(blood\s+in\s+(my\s+)?semen|hematospermia|haematospermia|sangre\s+en\s+el\s+semen|sang\s+dans\s+le\s+sperme|blut\s+im\s+sperma|krv\s+u\s+spermi|دم\s+في\s+السائل\s+المنوي)",
        "Blood in semen (hematospermia)",
        UrologyTopic.PROSTATE,
    ),
    (
        r"(bone\s+pain|persistent\s+(lower\s+)?back\s+pain|persistent\s+hip\s+pain|severe\s+pelvic\s+pain|unexplained\s+back\s+pain|dolor\s+persistente\s+de\s+espalda|douleur\s+persistante\s+au\s+dos|anhaltende\s+r[uü]ckenschmerzen|uporan\s+bol\s+u\s+le[dđ]ima|ألم\s+مستمر\s+في\s+أسفل\s+الظهر|腰痛.*続|कमर\s+या\s+कूल्हे\s+में\s+लगातार\s+दर्द|επ[ιί]μονος\s+π[οό]νος\s+στη\s+μ[εέ]ση|ge[cç]meyen\s+bel\s+a[gğ]r[ıi]s[ıi]|مسلسل\s+کمر\s+درد|nyeri\s+punggung\s+bawah\s+menetap|постоянная\s+боль\s+в\s+пояснице|maumivu\s+ya\s+mgongo\s+ya\s+muda\s+mrefu)",
        "Persistent lower back, hip, pelvic, or bone pain",
        UrologyTopic.PROSTATE,
    ),
    (
        r"(unexplained\s+weight\s+loss|losing\s+weight\s+without\s+trying)",
        "Unexplained weight loss",
        UrologyTopic.GENERAL,
    ),
    (
        r"(fever.{0,25}(urinat|pee|flank|kidney|prostate)|(urinat|pee|flank|kidney|prostate).{0,25}fever)",
        "Fever accompanied by urinary or flank symptoms",
        UrologyTopic.PROSTATITIS_PELVIC,
    ),
    (
        r"(hard\s+to\s+empty\s+bladder|can'?t\s+empty\s+(my\s+)?bladder|severe\s+difficulty\s+urinating|straining\s+heavily\s+to\s+pee)",
        "Significant difficulty emptying the bladder",
        UrologyTopic.BPH,
    ),
]

# Moderate-priority / persistent lower urinary tract & pelvic symptoms to discuss with a doctor
MODERATE_SYMPTOMS: List[Tuple[str, str, UrologyTopic]] = [
    (
        r"(waking\s+up\s+(often|multiple\s+times|frequently)?\s*(at\s+night\s+)?to\s+(pee|urinate)|nighttime\s+urination|nocturia|peeing\s+at\s+night|orinar\s+de\s+noche|uriner\s+la\s+nuit|nachts\s+wasserlassen|no[cć]no\s+mokrenje|التبول\s+الليلي|夜間頻尿|रात\s+में\s+बार[- ]बार\s+पेशाब|νυχτουρ[ιί]α|gece\s+s[ıi]k\s+idrara|رات\s+کو\s+بار\s+بار\s+پیشاب|sering\s+buang\s+air\s+kecil\s+malam|частое\s+ночное\s+мочеиспускание|kukojoa\s+mara\s+kwa\s+mara\s+usiku)",
        "Frequent nighttime urination (nocturia)",
        UrologyTopic.BPH,
    ),
    (
        r"(weak\s+(urine\s+)?stream|slow\s+(urine\s+)?stream|interrupted\s+stream|hesitancy|trouble\s+starting\s+to\s+(pee|urinate)|dribbling|incomplete\s+emptying|chorro\s+d[eé]bil|jet\s+urinaire\s+faible|schwacher\s+harnstrahl|slab\s+mlaz|ضعف\s+تدفق\s+البول|尿の勢いが弱い|कमजोर\s+पेशाब\s+की\s+धार|αδ[υύ]ναμη\s+ρο[ηή]\s+ο[υύ]ρων|zay[ıi]f\s+idrar\s+ak[ıi][sş][ıi]|پیشاب\s+کی\s+دھار\s+کمزور|aliran\s+urin\s+lemah|слабая\s+струя\s+мочи|mkojo\s+dhaifu)",
        "Weak or interrupted urine stream / hesitancy",
        UrologyTopic.BPH,
    ),
    (
        r"(burning\s+(when\s+)?(peeing|urinating)|painful\s+urination|dysuria|stinging\s+when\s+(peeing|urinating)|ardor\s+al\s+orinar|br[uû]lures?\s+en\s+urinant|brennen\s+beim\s+wasserlassen|peckanje\s+pri\s+mokrenju|حرقة\s+أثناء\s+التبول|排尿痛|पेशाब\s+में\s+जलन|τσ[οο][υύ]ξιμο\s+κατ[αά]\s+την\s+ο[υύ]ρηση|idrar\s+yaparken\s+yanma|پیشاب\s+کرتے\s+وقت\s+جلن|nyeri\s+atau\s+perih\s+saat\s+buang\s+air\s+kecil|жжение\s+при\s+мочеиспускании|maumivu\s+au\s+kuwaka\s+wakati\s+wa\s+kukojoa)",
        "Burning or pain during urination (dysuria)",
        UrologyTopic.BLADDER_URINARY,
    ),
    (
        r"\b(urinary\s+urgency|sudden\s+urge\s+to\s+(pee|urinate)|frequent\s+urination|peeing\s+(more\s+)?often|overactive\s+bladder|leakage|incontinence)\b",
        "Urinary urgency, frequency, or leakage",
        UrologyTopic.BLADDER_URINARY,
    ),
    (
        r"\b(pelvic\s+(pain|discomfort|pressure)|perineal\s+pain|groin\s+pain|painful\s+ejaculation)\b",
        "Pelvic, perineal, or ejaculatory discomfort",
        UrologyTopic.PROSTATITIS_PELVIC,
    ),
    (
        r"\b(erectile\s+dysfunction|new\s+erection\s+(problems|trouble))\b",
        "New erectile changes",
        UrologyTopic.PROSTATE,
    ),
    (
        r"\b(flank\s+pain|side\s+pain|kidney\s+stone)\b",
        "Flank or kidney-area discomfort",
        UrologyTopic.PROSTATITIS_PELVIC,
    ),
]

FAMILY_HISTORY_PATTERNS: List[Tuple[str, str, UrologyTopic, int]] = [
    (r"\b(brca|brca1|brca2)\b", "Known BRCA1/BRCA2 genetic history", UrologyTopic.PROSTATE, 3),
    (r"\b(lynch\s+syndrome)\b", "Known Lynch syndrome family history", UrologyTopic.PROSTATE, 3),
    (r"\b(prostate\s+cancer)\b", "Family history of prostate cancer", UrologyTopic.PROSTATE, 2),
    (r"\b(bladder\s+cancer|kidney\s+cancer)\b", "Family history of bladder or kidney cancer", UrologyTopic.BLADDER_URINARY, 2),
    (r"\b(african|caribbean|black\s+ancestry|black\s+heritage)\b", "Higher-risk ancestry for prostate cancer (earlier screening discussion)", UrologyTopic.PROSTATE, 2),
    (r"\b(father|brother|uncle|grandfather|family)\b.*\b(cancer)\b", "Family history of cancer", UrologyTopic.GENERAL, 1),
]

LIFESTYLE_PATTERNS: List[Tuple[str, str]] = [
    (r"\b(smok(e|ing|er)|cigarettes|vaping|tobacco)\b", "Tobacco/smoking exposure (key bladder health risk factor)"),
    (r"\b(heavy\s+caffeine|lots\s+of\s+coffee|energy\s+drinks|heavy\s+alcohol|regular\s+alcohol|evening\s+fluids)\b", "Bladder irritants (caffeine/alcohol/evening fluids)"),
    (r"\b(sedentary|no\s+exercise|rarely\s+exercise|overweight|obesity|high\s+bmi)\b", "Modifiable weight/activity factors"),
    (r"\b(chemical\s+exposure|industrial\s+dyes|rubber|paint\s+fumes)\b", "Occupational chemical exposure"),
]


def parse_age_from_text(text: str) -> int | None:
    """Extract a plausible adult age (18–120) from user text."""
    match = re.search(r"\b(\d{2,3})\b", text)
    if match:
        val = int(match.group(1))
        if 18 <= val <= 120:
            return val
    return None


def get_age_group(age: int | None) -> str | None:
    if age is None:
        return None
    if age < 40:
        return "Under 40"
    if age < 45:
        return "40–44"
    if age < 50:
        return "45–49"
    if age < 70:
        return "50–69"
    return "70+"


def extract_profile_signals(text: str, profile: IntakeProfile) -> IntakeProfile:
    """Parse free-text mentions of symptoms, family history, prior PSA/urinary info, or lifestyle."""
    lower = text.lower()

    # Check higher-risk ancestry mentions
    if re.search(r"\b(african|caribbean|black\s+ancestry|black\s+heritage)\b", lower):
        profile.higher_risk_ancestry = True

    # Check prior PSA or BPH/UTI history
    if re.search(r"\b(had\s+a\s+psa|psa\s+test\s+(recently|last\s+year|within)|checked\s+my\s+psa)\b", lower):
        profile.had_psa_test = True
    elif re.search(r"\b(never\s+had\s+a\s+psa|no\s+psa\s+test|haven'?t\s+had\s+a\s+psa)\b", lower):
        profile.had_psa_test = False

    if re.search(r"\b(enlarged\s+prostate|bph|kidney\s+stone|prostatitis|recurrent\s+uti)\b", lower):
        profile.history_of_bph_or_uti = True

    # Family history signals
    for pattern, label, _, _ in FAMILY_HISTORY_PATTERNS:
        if re.search(pattern, lower) and label not in profile.family_history:
            if not re.search(r"\b(no|none|don'?t\s+have|never)\b.{0,25}" + pattern, lower):
                profile.family_history.append(label)

    # Lifestyle signals
    for pattern, label in LIFESTYLE_PATTERNS:
        if re.search(pattern, lower) and label not in profile.lifestyle_factors:
            if not re.search(r"\b(no|never|don'?t|non[- ]?smoker|quit)\b.{0,20}" + pattern, lower):
                profile.lifestyle_factors.append(label)

    # Symptom signals (skip negated mentions)
    for pattern, label, _ in HIGH_PRIORITY_SYMPTOMS + MODERATE_SYMPTOMS:
        if re.search(pattern, lower) and label not in profile.symptoms:
            if not re.search(r"\b(no|none|without|never|don'?t\s+have|not\s+having)\b.{0,25}" + pattern, lower):
                profile.symptoms.append(label)

    return profile


def evaluate_risk(profile: IntakeProfile, latest_text: str = "", language: str = "en") -> RiskAssessment:
    """Evaluate awareness risk tier (Low / Moderate / High) from intake profile + latest message."""
    combined_symptoms_text = " ".join(
        filter(None, [profile.symptoms_raw, " ".join(profile.symptoms), latest_text])
    ).lower()
    combined_family_text = " ".join(
        filter(None, [profile.family_history_raw, " ".join(profile.family_history), latest_text])
    ).lower()

    indicators: List[str] = []
    topics: Set[UrologyTopic] = set()
    score = 0
    high_flag = False

    # 1. Evaluate high-priority symptoms
    for pattern, label, topic in HIGH_PRIORITY_SYMPTOMS:
        if re.search(pattern, combined_symptoms_text):
            if not re.search(
                r"\b(no|none|without|never|don'?t\s+have|not\s+having)\b.{0,25}" + pattern,
                combined_symptoms_text,
            ):
                if label not in indicators:
                    indicators.append(label)
                topics.add(topic)
                score += 4
                high_flag = True

    # 2. Evaluate moderate symptoms
    moderate_count = 0
    for pattern, label, topic in MODERATE_SYMPTOMS:
        if re.search(pattern, combined_symptoms_text):
            if not re.search(
                r"\b(no|none|without|never|don'?t\s+have|not\s+having)\b.{0,25}" + pattern,
                combined_symptoms_text,
            ):
                if label not in indicators:
                    indicators.append(label)
                    moderate_count += 1
                topics.add(topic)
                score += 2

    # Persistent LUTS/BPH cluster (2+ lower urinary tract symptoms)
    if moderate_count >= 2 and (UrologyTopic.BPH in topics or UrologyTopic.BLADDER_URINARY in topics):
        score += 2

    # 2b. Evaluate structured IPSS score if shared (0–7 Mild, 8–19 Moderate, 20–35 Severe)
    ipss_match = re.search(r"\bipss(?:\s+score)?(?:\s+is|\s*[:=])?\s*(\d{1,2})\s*(?:/\s*35)?\b", combined_symptoms_text)
    if ipss_match:
        ipss_val = int(ipss_match.group(1))
        if 0 <= ipss_val <= 35:
            topics.add(UrologyTopic.BPH)
            if ipss_val >= 20:
                label = f"Severe IPSS urinary symptom score ({ipss_val}/35)"
                if label not in indicators:
                    indicators.append(label)
                score += 6
                high_flag = True
            elif ipss_val >= 8:
                label = f"Moderate IPSS urinary symptom score ({ipss_val}/35)"
                if label not in indicators:
                    indicators.append(label)
                score += 3
                moderate_count += 1

    # 3. Evaluate family history / hereditary / ancestry factors
    for pattern, label, topic, weight in FAMILY_HISTORY_PATTERNS:
        if re.search(pattern, combined_family_text):
            if not re.search(
                r"\b(no|none|don'?t\s+have|never)\b.{0,25}" + pattern,
                combined_family_text,
            ):
                if label not in indicators:
                    indicators.append(label)
                topics.add(topic)
                score += weight

    # 4. Evaluate lifestyle factors
    for factor in profile.lifestyle_factors:
        if factor not in indicators:
            indicators.append(factor)
            score += 1
            if "Tobacco/smoking" in factor:
                topics.add(UrologyTopic.BLADDER_URINARY)

    # 5. Age- and risk-based screening recommendations
    screening_recs: List[str] = []
    age = profile.age
    has_higher_prostate_risk = bool(profile.higher_risk_ancestry) or any(
        k in ind for ind in indicators for k in ("BRCA", "Lynch", "prostate cancer", "ancestry")
    )

    if age is not None:
        if 50 <= age <= 69:
            screening_recs.append(
                "Discuss PSA blood test shared decision-making with your GP or urologist (major guidelines such as AUA, ACS, and USPSTF recommend individualized PSA discussions for ages 50–69)."
            )
            topics.add(UrologyTopic.PROSTATE)
        elif 40 <= age < 50 and has_higher_prostate_risk:
            screening_recs.append(
                "Because of your family history, genetic background, or ancestry, consider discussing an earlier baseline PSA blood test starting around age 40–45 with your doctor."
            )
            topics.add(UrologyTopic.PROSTATE)
        elif 45 <= age < 50:
            screening_recs.append(
                "Starting in your mid-to-late 40s, ask your doctor when a baseline PSA discussion makes sense based on your family and personal health history."
            )
            topics.add(UrologyTopic.PROSTATE)
        elif age >= 70:
            screening_recs.append(
                "For ages 70+, prostate screening decisions are individualized based on overall health, life expectancy, and prior PSA history — discuss what is right for you with your doctor."
            )
            topics.add(UrologyTopic.PROSTATE)
        else:
            screening_recs.append(
                "Routine PSA screening is generally not needed under age 40 without strong hereditary risk, but always have new urinary symptoms (such as burning, blood in urine, or pelvic pain) checked promptly."
            )
            topics.add(UrologyTopic.BLADDER_URINARY)
    else:
        screening_recs.append(
            "Discuss age-appropriate PSA blood test shared decision-making (typically ages 50–69, or 40–45 with higher risk) and urinary health check-ins with a GP or urologist."
        )

    if has_higher_prostate_risk:
        screening_recs.append(
            "Because of your family or genetic history, ask a clinician whether earlier PSA monitoring or genetic counseling (e.g., BRCA2/Lynch) is appropriate."
        )

    if UrologyTopic.BPH in topics:
        screening_recs.append(
            "Consider tracking your urinary symptoms for 1–2 weeks (or completing an IPSS symptom score) to share with your doctor — enlarged prostate (BPH) is very common and treatable."
        )

    if any("Tobacco/smoking" in ind for ind in indicators):
        screening_recs.append(
            "Smoking is the leading modifiable risk factor for bladder cancer; ask your clinician about quitting support and report any blood in urine right away."
        )

    # 6. Determine Risk Awareness Tier (localized headline & summary)
    t_risk = get_translation(language)["risk"]
    if high_flag or score >= 6:
        tier = RiskTier.HIGH
        headline, summary = t_risk["high"]
        recommend_doctor = True
        urgent = True
    elif score >= 3 or moderate_count >= 1:
        tier = RiskTier.MODERATE
        headline, summary = t_risk["moderate"]
        recommend_doctor = True
        urgent = False
    else:
        tier = RiskTier.LOW
        headline, summary = t_risk["low"]
        recommend_doctor = False
        urgent = False

    if not topics:
        topics = {UrologyTopic.GENERAL, UrologyTopic.PROSTATE, UrologyTopic.BLADDER_URINARY}

    return RiskAssessment(
        tier=tier,
        headline=headline,
        summary=summary,
        triggered_indicators=indicators,
        screening_recommendations=screening_recs,
        relevant_topics=sorted(topics, key=lambda t: t.value),
        recommend_doctor_visit=recommend_doctor,
        urgent_evaluation_advised=urgent,
    )
