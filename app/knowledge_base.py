"""Curated public-health knowledge base & trusted urology/prostate awareness resource retriever.

Grounded in established public-health guidance (WHO, NHS, CDC, ACS, AUA / Urology Care Foundation,
Prostate Cancer UK, and NIDDK). Educational awareness only — never diagnostic.
"""

from dataclasses import dataclass
from typing import List, Set

from app.models import AwarenessArticle, HospitalDirectoryEntry, UrologyTopic


@dataclass(frozen=True)
class KnowledgeEntry:
    id: str
    topic: UrologyTopic
    title: str
    keywords: List[str]
    early_warning_signs: List[str]
    prevention_strategies: List[str]
    screening_guidance: str
    summary: str


KNOWLEDGE_BASE: List[KnowledgeEntry] = [
    KnowledgeEntry(
        id="kb-prostate",
        topic=UrologyTopic.PROSTATE,
        title="Prostate Cancer Awareness, PSA Screening & Early Signs",
        keywords=[
            "prostate", "psa", "dre", "mri", "pi-rads", "pirads", "gleason",
            "biopsy", "brca", "brca2", "lynch", "back pain", "hip pain", "bone pain",
            "blood in semen", "hematospermia", "erectile", "african", "caribbean",
        ],
        early_warning_signs=[
            "Early prostate cancer often has no symptoms at all, which is why informed screening discussions matter",
            "Difficulty starting urination, weak or interrupted urine flow, or frequent urination (especially at night) — though these are most often caused by benign enlarged prostate (BPH)",
            "Blood in the urine or blood in the semen",
            "Persistent, unexplained pain in the lower back, hips, or pelvis",
            "Unexplained weight loss or persistent fatigue",
        ],
        prevention_strategies=[
            "Know your family history (father or brother with prostate cancer, or BRCA1/BRCA2 / Lynch syndrome)",
            "Understand higher-risk ancestry (Black / African / Caribbean men face higher risk and benefit from earlier screening discussions)",
            "Maintain regular physical activity, a balanced diet rich in vegetables/legumes, and a healthy weight",
            "Avoid smoking and discuss individualized screening timing with your GP or urologist",
        ],
        screening_guidance=(
            "Major guidelines (AUA, ACS, USPSTF, NHS) emphasize shared decision-making around the PSA blood test: "
            "typically starting discussions at age 50 for average risk, age 45 for higher risk (Black men or those with a "
            "first-degree relative diagnosed under 65), and age 40 for very high genetic risk (such as BRCA2 or multiple affected relatives)."
        ),
        summary=(
            "Prostate cancer is one of the most common cancers in men and is highly treatable when detected early. "
            "Because early stages rarely cause symptoms, discussing PSA testing based on age and personal risk is key."
        ),
    ),
    KnowledgeEntry(
        id="kb-bph",
        topic=UrologyTopic.BPH,
        title="Enlarged Prostate (BPH) & Lower Urinary Tract Symptoms (LUTS)",
        keywords=[
            "bph", "enlarged prostate", "weak stream", "slow stream", "nocturia",
            "nighttime", "night", "dribbling", "hesitancy", "straining", "incomplete",
            "emptying", "ipss", "luts", "uroflow", "flow", "retention",
        ],
        early_warning_signs=[
            "Waking up frequently at night to urinate (nocturia)",
            "A weak, slow, or stop-and-start urine stream",
            "Difficulty or hesitation when starting to urinate, or straining to pass urine",
            "Dribbling at the end of urination or feeling like the bladder has not fully emptied",
            "Urgent need to urinate or sudden inability to pass urine (acute urinary retention — needs urgent care)",
        ],
        prevention_strategies=[
            "Limit fluids — especially caffeine and alcohol — in the 2–3 hours before bedtime",
            "Practice double voiding (urinating, waiting a moment, and trying again gently) if advised by your clinician",
            "Stay physically active and manage blood pressure, blood sugar, and healthy weight",
            "Review over-the-counter decongestants or antihistamines with a pharmacist, as some can worsen urinary flow",
        ],
        screening_guidance=(
            "A GP or urologist can evaluate LUTS/BPH with a symptom questionnaire (IPSS), urinalysis, "
            "prostate check, PSA test (if appropriate), and sometimes a bladder scan or uroflowmetry. "
            "BPH is benign (non-cancerous) and has many effective lifestyle, medication, and procedural options."
        ),
        summary=(
            "Benign Prostatic Hyperplasia (BPH) is a very common, non-cancerous enlargement of the prostate as men age. "
            "Although it shares urinary symptoms with other conditions, a simple clinical check can clarify the cause and bring relief."
        ),
    ),
    KnowledgeEntry(
        id="kb-bladder-urinary",
        topic=UrologyTopic.BLADDER_URINARY,
        title="Bladder & Urinary Tract Health (Blood in Urine, UTIs & Bladder Awareness)",
        keywords=[
            "bladder", "urine", "urinary", "hematuria", "haematuria", "blood in urine",
            "pink urine", "red urine", "uti", "infection", "burning", "dysuria",
            "urgency", "frequency", "incontinence", "leakage", "overactive", "smoking",
        ],
        early_warning_signs=[
            "Visible blood in the urine (pink, red, or cola-colored) — even once, and even if completely painless",
            "Burning, stinging, or pain when urinating (dysuria)",
            "Sudden, strong urges to urinate, increased daytime frequency, or urine leakage",
            "Cloudy or strong-smelling urine accompanied by lower abdominal discomfort",
            "Persistent urinary symptoms that do not clear up after standard UTI evaluation",
        ],
        prevention_strategies=[
            "Stop smoking — tobacco use is the single largest modifiable risk factor for bladder cancer",
            "Stay well hydrated with water throughout the day unless advised otherwise by your doctor",
            "Limit bladder irritants (excess caffeine, alcohol, carbonated or artificially sweetened drinks) if you have urgency",
            "Use protective equipment if working with industrial dyes, rubber, leather, or chemical solvents",
        ],
        screening_guidance=(
            "There is no routine population screening test for bladder cancer in people without symptoms, "
            "so prompt evaluation of any visible blood in urine (hematuria) — typically with a urinalysis, "
            "imaging, and sometimes cystoscopy — is essential. Burning or urgency is often a treatable UTI or overactive bladder."
        ),
        summary=(
            "Bladder and urinary tract symptoms are frequently caused by treatable infections or overactive bladder, "
            "but visible blood in the urine should always be evaluated promptly by a healthcare professional."
        ),
    ),
    KnowledgeEntry(
        id="kb-prostatitis-pelvic",
        topic=UrologyTopic.PROSTATITIS_PELVIC,
        title="Prostatitis, Pelvic Pain & Kidney / Urinary Stone Awareness",
        keywords=[
            "prostatitis", "pelvic", "perineal", "groin", "ejaculation", "painful ejaculation",
            "kidney", "stone", "flank", "fever", "chills", "testicular", "scrotal",
        ],
        early_warning_signs=[
            "Aching or pressure in the pelvis, perineum (area between scrotum and rectum), groin, or lower back",
            "Pain or burning during urination or ejaculation",
            "Sharp side/flank pain radiating toward the groin (possible kidney or ureteral stone)",
            "Fever, chills, nausea, or body aches alongside urinary symptoms (needs urgent medical evaluation)",
        ],
        prevention_strategies=[
            "Drink plenty of water to keep urine pale yellow and help prevent kidney stones and urinary infections",
            "Avoid prolonged sitting on hard surfaces or intense cycling if experiencing pelvic/perineal soreness",
            "Seek early evaluation for urinary infections before they spread to the prostate or kidneys",
            "Track triggers (stress, spicy foods, caffeine, dehydration) in a brief symptom journal",
        ],
        screening_guidance=(
            "Evaluation usually begins with a urinalysis and urine culture to check for bacterial infection, "
            "and may include blood tests or ultrasound/CT imaging if kidney stones or persistent pelvic pain are suspected. "
            "High fever with urinary or flank pain requires urgent in-person care."
        ),
        summary=(
            "Prostatitis (inflammation or infection of the prostate) and kidney stones can affect adults of any age, "
            "not just older men. Prompt medical assessment helps rule out infection and guide targeted relief."
        ),
    ),
]


TRUSTED_ARTICLES: List[AwarenessArticle] = [
    AwarenessArticle(
        id="art-cdc-prostate",
        title="Prostate Cancer Basics, Symptoms & Screening",
        source="Centers for Disease Control and Prevention (CDC)",
        url="https://www.cdc.gov/prostate-cancer/about/index.html",
        topics=[UrologyTopic.PROSTATE, UrologyTopic.GENERAL],
        summary="Clear overview of prostate cancer risk factors, PSA screening decisions, and early awareness.",
    ),
    AwarenessArticle(
        id="art-nhs-prostate",
        title="Prostate Cancer — Symptoms & PSA Testing",
        source="NHS",
        url="https://www.nhs.uk/conditions/prostate-cancer/symptoms/",
        topics=[UrologyTopic.PROSTATE],
        summary="Patient-friendly guide to prostate symptoms, when to see a GP, and what a PSA blood test checks.",
    ),
    AwarenessArticle(
        id="art-acs-prostate",
        title="Prostate Cancer Early Detection & Screening Guidelines",
        source="American Cancer Society (ACS)",
        url="https://www.cancer.org/cancer/types/prostate-cancer/detection-diagnosis-staging/acs-recommendations.html",
        topics=[UrologyTopic.PROSTATE, UrologyTopic.GENERAL],
        summary="Age- and risk-based guidance (ages 40, 45, and 50) for informed PSA screening discussions.",
    ),
    AwarenessArticle(
        id="art-nhs-bph",
        title="Benign Prostate Enlargement (BPH) Guide",
        source="NHS",
        url="https://www.nhs.uk/conditions/prostate-enlargement/",
        topics=[UrologyTopic.BPH],
        summary="Understanding weak stream, nighttime urination, and non-cancerous prostate enlargement.",
    ),
    AwarenessArticle(
        id="art-niddk-bph",
        title="Prostate Enlargement (Benign Prostatic Hyperplasia)",
        source="NIDDK (National Institutes of Health)",
        url="https://www.niddk.nih.gov/health-information/urologic-diseases/prostate-problems/prostate-enlargement-benign-prostatic-hyperplasia",
        topics=[UrologyTopic.BPH, UrologyTopic.GENERAL],
        summary="Evidence-based overview of BPH symptoms, diagnosis, and lifestyle tips.",
    ),
    AwarenessArticle(
        id="art-nhs-blood-urine",
        title="Blood in Urine (Haematuria) — When to Get Checked",
        source="NHS",
        url="https://www.nhs.uk/conditions/blood-in-urine/",
        topics=[UrologyTopic.BLADDER_URINARY],
        summary="Why any visible blood in urine should always be checked by a doctor, and common causes.",
    ),
    AwarenessArticle(
        id="art-acs-bladder",
        title="Bladder Cancer Signs, Symptoms & Risk Factors",
        source="American Cancer Society (ACS)",
        url="https://www.cancer.org/cancer/types/bladder-cancer/detection-diagnosis-staging/signs-and-symptoms.html",
        topics=[UrologyTopic.BLADDER_URINARY],
        summary="Key warning signs of bladder conditions, smoking risk awareness, and diagnostic steps.",
    ),
    AwarenessArticle(
        id="art-nhs-prostatitis",
        title="Prostatitis — Symptoms, Causes & Seeing a Doctor",
        source="NHS",
        url="https://www.nhs.uk/conditions/prostatitis/",
        topics=[UrologyTopic.PROSTATITIS_PELVIC],
        summary="Plain-language guide to pelvic pain, painful urination, and acute vs. chronic prostatitis.",
    ),
    AwarenessArticle(
        id="art-niddk-uti",
        title="Urinary Tract Infections (UTIs) & Bladder Health",
        source="NIDDK (National Institutes of Health)",
        url="https://www.niddk.nih.gov/health-information/urologic-diseases/bladder-infection-uti-in-adults",
        topics=[UrologyTopic.BLADDER_URINARY, UrologyTopic.PROSTATITIS_PELVIC, UrologyTopic.GENERAL],
        summary="Recognizing UTI symptoms, prevention tips, and when to seek prompt medical care.",
    ),
]


HOSPITAL_DIRECTORY: List[HospitalDirectoryEntry] = [
    HospitalDirectoryEntry(
        id="dir-royal-marsden",
        name="The Royal Marsden Hospital — Urology Unit",
        region="uk",
        region_label="United Kingdom (London & Surrey)",
        organization="The Royal Marsden NHS Foundation Trust",
        url="https://www.royalmarsden.nhs.uk/our-consultants-and-units/urology-unit",
        description="World-leading specialist urology & prostate cancer centre (NHS & Private care, SPEED rapid diagnostics, London & Sutton).",
    ),
    HospitalDirectoryEntry(
        id="dir-uclh-urology",
        name="UCLH — Westmoreland Street Urology & Prostate Centre",
        region="uk",
        region_label="United Kingdom (London)",
        organization="University College London Hospitals NHS Trust",
        url="https://www.uclh.nhs.uk/our-services/find-service/urology-services",
        description="National centre of excellence for urological cancers, robotic prostate surgery, focal therapy, BPH, and stone services.",
    ),
    HospitalDirectoryEntry(
        id="dir-guys-urology",
        name="Guy's Hospital — Urology Centre",
        region="uk",
        region_label="United Kingdom (London)",
        organization="Guy's and St Thomas' NHS Foundation Trust",
        url="https://www.guysandstthomas.nhs.uk/our-services/urology",
        description="Specialist prostate diagnostics, robotic surgery, multidisciplinary urology clinics, and survivorship support.",
    ),
    HospitalDirectoryEntry(
        id="dir-imperial-urology",
        name="Charing Cross & St Mary's — Imperial Urology",
        region="uk",
        region_label="United Kingdom (London)",
        organization="Imperial College Healthcare NHS Trust",
        url="https://www.imperial.nhs.uk/services/urology",
        description="North West London hub for RAPID prostate MRI diagnostics, HIFU focal therapy, robotic surgery, and clinical trials.",
    ),
    HospitalDirectoryEntry(
        id="dir-christie-urology",
        name="The Christie — Urology & Prostate Cancer Centre",
        region="uk",
        region_label="United Kingdom (Manchester)",
        organization="The Christie NHS Foundation Trust",
        url="https://www.christie.nhs.uk/",
        description="European Prostate Cancer Centre of Excellence offering advanced radiotherapy, robotic surgery, and specialist nursing care.",
    ),
    HospitalDirectoryEntry(
        id="dir-addenbrookes-urology",
        name="Addenbrooke's Hospital — Urology & CamPARI Prostate",
        region="uk",
        region_label="United Kingdom (Cambridge)",
        organization="Cambridge University Hospitals NHS Trust",
        url="https://www.cuh.nhs.uk/our-services/urology/",
        description="3T MRI-led prostate diagnostics, one of the UK's largest robotic prostatectomy programmes, and comprehensive urology care.",
    ),
    HospitalDirectoryEntry(
        id="dir-oxford-urology",
        name="Churchill Hospital — Oxford Urology Department",
        region="uk",
        region_label="United Kingdom (Oxford)",
        organization="Oxford University Hospitals NHS Trust",
        url="https://www.ouh.nhs.uk/services/departments/specialist-surgery/urology/",
        description="Specialist teams for prostate, bladder, renal, reconstructive urology, and kidney stone management.",
    ),
    HospitalDirectoryEntry(
        id="dir-nhs-urology",
        name="NHS Find Urology Services & Hospitals",
        region="uk",
        region_label="United Kingdom",
        organization="NHS",
        url="https://www.nhs.uk/service-search/other-health-services/urology",
        description="Search NHS hospitals and urology clinics near your UK postcode.",
    ),
    HospitalDirectoryEntry(
        id="dir-pcuk-nurses",
        name="Prostate Cancer UK — Specialist Nurses",
        region="uk",
        region_label="United Kingdom",
        organization="Prostate Cancer UK",
        url="https://prostatecanceruk.org/get-support/our-specialist-nurses",
        description="Free confidential support from specialist prostate nurses (UK).",
    ),
    HospitalDirectoryEntry(
        id="dir-msk-prostate",
        name="Memorial Sloan Kettering — Prostate & Urologic Cancers",
        region="us",
        region_label="United States (New York)",
        organization="Memorial Sloan Kettering Cancer Center (MSK)",
        url="https://www.mskcc.org/cancer-care/types/prostate",
        description="Sidney Kimmel Center for Prostate & Urologic Cancers: MRI-guided diagnostics, active surveillance, robotic surgery, and clinical trials.",
    ),
    HospitalDirectoryEntry(
        id="dir-mayo-urology",
        name="Mayo Clinic — Department of Urology",
        region="us",
        region_label="United States (MN, AZ, FL)",
        organization="Mayo Clinic",
        url="https://www.mayoclinic.org/departments-centers/urology",
        description="NCI-designated comprehensive prostate cancer and BPH care (HoLEP, robotic surgery, proton therapy, and focal therapy).",
    ),
    HospitalDirectoryEntry(
        id="dir-hopkins-brady",
        name="Johns Hopkins — Brady Urological Institute",
        region="us",
        region_label="United States (Baltimore, MD)",
        organization="Johns Hopkins Medicine",
        url="https://www.hopkinsmedicine.org/brady-urology-institute",
        description="Global pioneer in prostate precision medicine, active surveillance, robotic prostatectomy, TULSA, and Aquablation.",
    ),
    HospitalDirectoryEntry(
        id="dir-cleveland-glickman",
        name="Cleveland Clinic — Glickman Urological & Kidney Institute",
        region="us",
        region_label="United States (Ohio & Florida)",
        organization="Cleveland Clinic",
        url="https://my.clevelandclinic.org/departments/urology-kidney",
        description="Top-ranked integrated urology and nephrology institute covering urologic cancers, BPH, kidney stones, and reconstruction.",
    ),
    HospitalDirectoryEntry(
        id="dir-mdanderson-gu",
        name="MD Anderson — Genitourinary Cancer Center",
        region="us",
        region_label="United States (Houston, TX)",
        organization="UT MD Anderson Cancer Center",
        url="https://www.mdanderson.org/cancer-types/prostate-cancer.html",
        description="Multidisciplinary prostate & bladder cancer clinics combining urologic oncology, proton therapy, and clinical trials.",
    ),
    HospitalDirectoryEntry(
        id="dir-aua-urologist",
        name="Find a Urologist (AUA Directory)",
        region="us",
        region_label="United States",
        organization="Urology Care Foundation / AUA",
        url="https://www.urologyhealth.org/find-a-urologist",
        description="Locate board-certified urologists by ZIP code, city, or specialty.",
    ),
    HospitalDirectoryEntry(
        id="dir-nci-centers",
        name="NCI-Designated Cancer Centers",
        region="us",
        region_label="United States",
        organization="National Cancer Institute (NIH)",
        url="https://www.cancer.gov/research/infrastructure/cancer-centers/find",
        description="Find major accredited academic hospitals and cancer centers across the US.",
    ),
    HospitalDirectoryEntry(
        id="dir-martini-klinik",
        name="Martini-Klinik at UKE — Prostate Cancer Center",
        region="eu",
        region_label="Europe (Hamburg, Germany)",
        organization="University Medical Center Hamburg-Eppendorf",
        url="https://www.martini-klinik.de/en/",
        description="World's largest dedicated prostate cancer centre specializing in nerve-sparing surgery, focal therapy, and outcomes tracking.",
    ),
    HospitalDirectoryEntry(
        id="dir-gustave-roussy",
        name="Gustave Roussy — Uro-Oncology",
        region="eu",
        region_label="Europe (Paris, France)",
        organization="Gustave Roussy",
        url="https://www.gustaveroussy.fr/en",
        description="Europe's leading comprehensive cancer centre offering multidisciplinary prostate, bladder, and kidney cancer care.",
    ),
    HospitalDirectoryEntry(
        id="dir-avl-nki",
        name="Antoni van Leeuwenhoek / Netherlands Cancer Institute",
        region="eu",
        region_label="Europe (Amsterdam, Netherlands)",
        organization="NKI-AVL",
        url="https://www.avl.nl/en/",
        description="Internationally renowned cancer hospital and research institute for prostate, bladder, and urological oncology.",
    ),
    HospitalDirectoryEntry(
        id="dir-ieo-milan",
        name="IEO — European Institute of Oncology (Urology)",
        region="eu",
        region_label="Europe (Milan, Italy)",
        organization="Istituto Europeo di Oncologia",
        url="https://www.ieo.it/en/",
        description="Leading Italian & European centre for robotic urological surgery, precision radiotherapy, and prostate diagnostics.",
    ),
    HospitalDirectoryEntry(
        id="dir-karolinska-urology",
        name="Karolinska University Hospital — Urology",
        region="eu",
        region_label="Europe (Stockholm, Sweden)",
        organization="Karolinska University Hospital",
        url="https://www.karolinska.se/en/",
        description="Nordic leader in prostate screening research (Stockholm3), robotic urology, and multidisciplinary cancer care.",
    ),
    HospitalDirectoryEntry(
        id="dir-ukcs-belgrade-urology",
        name="Clinic of Urology (Klinika za urologiju UKCS) — Resavska 51",
        region="eu",
        region_label="Europe (Belgrade, Serbia)",
        organization="University Clinical Center of Serbia (UKCS)",
        url="https://www.kcs.ac.rs/",
        description="Leading national urology clinic at Resavska 51, Belgrade — prostate, bladder, urinary tract diagnostics & surgery (+381 11 2658-956 · urologija@kcs.ac.rs).",
    ),
    HospitalDirectoryEntry(
        id="dir-eau-patients",
        name="European Association of Urology Patient Hub",
        region="eu",
        region_label="Europe",
        organization="EAU",
        url="https://patients.uroweb.org/",
        description="Multilingual European urology guidance and specialist care pathways.",
    ),
    HospitalDirectoryEntry(
        id="dir-who-cancer",
        name="WHO Global Cancer & Health Resources",
        region="global",
        region_label="International",
        organization="World Health Organization (WHO)",
        url="https://www.who.int/health-topics/cancer",
        description="Global public-health screening and care guidance across regions.",
    ),
]


def list_hospital_directory(region: str = "all") -> List[HospitalDirectoryEntry]:
    """Return curated hospital & urologist finder links, optionally filtered by region."""
    norm = (region or "all").strip().lower()
    if norm in ("", "all"):
        return HOSPITAL_DIRECTORY
    return [entry for entry in HOSPITAL_DIRECTORY if entry.region == norm or entry.region == "global"]


def retrieve_knowledge(query: str, topics: List[UrologyTopic] | None = None, limit: int = 2) -> List[KnowledgeEntry]:
    """Retrieve the most relevant curated knowledge base entries for a query and/or topic list."""
    q_lower = query.lower()
    topic_set: Set[UrologyTopic] = set(topics or [])

    scored = []
    for entry in KNOWLEDGE_BASE:
        score = 0
        if entry.topic in topic_set:
            score += 4
        for kw in entry.keywords:
            if kw in q_lower:
                score += 2
        if score > 0:
            scored.append((score, entry))

    if not scored:
        return KNOWLEDGE_BASE[:limit]

    scored.sort(key=lambda item: item[0], reverse=True)
    return [entry for _, entry in scored[:limit]]


def recommend_articles(
    query: str = "",
    topics: List[UrologyTopic] | None = None,
    limit: int = 3,
) -> List[AwarenessArticle]:
    """Recommend trusted public-health awareness articles based on active topics and user message."""
    inferred_topics: Set[UrologyTopic] = set(topics or [])
    q_lower = query.lower()

    for entry in KNOWLEDGE_BASE:
        if any(kw in q_lower for kw in entry.keywords):
            inferred_topics.add(entry.topic)

    if not inferred_topics:
        inferred_topics = {UrologyTopic.GENERAL, UrologyTopic.PROSTATE, UrologyTopic.BLADDER_URINARY}

    scored = []
    for article in TRUSTED_ARTICLES:
        overlap = len(inferred_topics.intersection(article.topics))
        if overlap > 0:
            scored.append((overlap, article))

    scored.sort(key=lambda item: item[0], reverse=True)
    selected = [article for _, article in scored[:limit]]

    if len(selected) < 2:
        for article in TRUSTED_ARTICLES:
            if article not in selected:
                selected.append(article)
            if len(selected) >= limit:
                break

    return selected


def format_knowledge_for_prompt(entries: List[KnowledgeEntry]) -> str:
    """Render retrieved knowledge entries as concise context for the LLM system/user prompt."""
    if not entries:
        return ""
    blocks = []
    for entry in entries:
        signs = "; ".join(entry.early_warning_signs)
        prevention = "; ".join(entry.prevention_strategies)
        blocks.append(
            f"### {entry.title}\n"
            f"- Overview: {entry.summary}\n"
            f"- Early warning signs: {signs}\n"
            f"- Prevention: {prevention}\n"
            f"- Screening: {entry.screening_guidance}"
        )
    return "\n\n".join(blocks)
