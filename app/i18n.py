"""Internationalization (i18n) catalog for UroVivia.

Supports 16 languages with native UI strings, 5-step guided prostate & urinary
awareness prompts, quick replies, risk tier headlines, disclaimers, and RTL metadata.
"""

from typing import Dict, List, TypedDict


class LanguageMeta(TypedDict):
    code: str
    name: str
    native_name: str
    rtl: bool


SUPPORTED_LANGUAGES: List[LanguageMeta] = [
    {"code": "en", "name": "English", "native_name": "English", "rtl": False},
    {"code": "es", "name": "Spanish", "native_name": "Español", "rtl": False},
    {"code": "fr", "name": "French", "native_name": "Français", "rtl": False},
    {"code": "pt", "name": "Portuguese", "native_name": "Português", "rtl": False},
    {"code": "it", "name": "Italian", "native_name": "Italiano", "rtl": False},
    {"code": "de", "name": "German", "native_name": "Deutsch", "rtl": False},
    {"code": "sr", "name": "Serbian", "native_name": "Srpski", "rtl": False},
    {"code": "ar", "name": "Arabic", "native_name": "العربية", "rtl": True},
    {"code": "ja", "name": "Japanese", "native_name": "日本語", "rtl": False},
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "rtl": False},
    {"code": "el", "name": "Greek", "native_name": "Ελληνικά", "rtl": False},
    {"code": "tr", "name": "Turkish", "native_name": "Türkçe", "rtl": False},
    {"code": "ur", "name": "Urdu", "native_name": "اردو", "rtl": True},
    {"code": "id", "name": "Indonesian", "native_name": "Bahasa Indonesia", "rtl": False},
    {"code": "ru", "name": "Russian", "native_name": "Русский", "rtl": False},
    {"code": "sw", "name": "Swahili", "native_name": "Kiswahili", "rtl": False},
]

SUPPORTED_CODES = {lang["code"] for lang in SUPPORTED_LANGUAGES}


def normalize_language(code: str | None) -> str:
    if not code:
        return "en"
    clean = code.strip().lower().split("-")[0]
    return clean if clean in SUPPORTED_CODES else "en"


def get_language_meta(code: str) -> LanguageMeta:
    norm = normalize_language(code)
    for lang in SUPPORTED_LANGUAGES:
        if lang["code"] == norm:
            return lang
    return SUPPORTED_LANGUAGES[0]


EN_BASE: Dict = {
    "disclaimer": (
        "Educational awareness only — UroVivia does not provide medical diagnoses, "
        "prescriptions, or treatment plans. Always consult a qualified healthcare professional "
        "for personal medical advice or symptoms."
    ),
    "emergency": (
        "**Please seek immediate medical attention.**\n\n"
        "What you are describing — such as being completely unable to urinate (acute urinary retention), "
        "passing heavy blood clots in urine, high fever with shaking chills and flank/urinary pain, "
        "sudden severe testicular/pelvic pain, chest pain, shortness of breath, or fainting — needs urgent in-person evaluation.\n\n"
        "- Call your local emergency number (e.g., **911**, **999**, or **112**) or go to the nearest "
        "emergency department right away.\n"
        "- If someone is with you, let them know how you are feeling so they can help.\n\n"
        "UroVivia cannot provide emergency medical care."
    ),
    "greeting_guided": (
        "Hello and welcome to **UroVivia**, your Prostate & Urinary Health Awareness Assistant.\n\n"
        "I can walk you through a short, private **5-question awareness check** covering age, family & genetic background, "
        "prior PSA/urinary history, lifestyle, and any symptoms — and then share personalized preventive screening "
        "guidance and trusted educational resources.\n\n"
        "*Your session stays strictly in temporary memory and is never saved to disk. I provide health education "
        "and awareness only, not medical diagnoses.*"
    ),
    "greeting_free": (
        "Hello and welcome to **UroVivia**, your Prostate & Urinary Health Awareness Assistant.\n\n"
        "Ask me anything about **prostate cancer awareness, PSA testing, enlarged prostate (BPH), bladder & urinary tract health, "
        "or prostatitis** — including early warning signs, preventive screening guidelines, or how to prepare for a GP or urologist visit. "
        "Your chat is kept only in temporary memory and never stored on disk."
    ),
    "steps": {
        "age": (
            "First, what is your **age** (or age range)? This helps tailor PSA screening and urinary health awareness.",
            [("Under 40", "I am 34"), ("40–44", "I am 42"), ("45–49", "I am 47"), ("50–69", "I am 58"), ("70+", "I am 73")],
        ),
        "family_history": (
            "Thank you. Do you have any **family or genetic history** of prostate, bladder, or kidney cancer "
            "(such as a father or brother with prostate cancer, BRCA1/BRCA2, Lynch syndrome, or Black/African/Caribbean ancestry)?",
            [
                ("No known family history", "No known family history of prostate or urinary cancer"),
                ("Father / brother had prostate cancer", "My father or brother had prostate cancer"),
                ("BRCA / Lynch syndrome", "Known BRCA2 or Lynch syndrome in family"),
                ("African / Caribbean ancestry", "African or Caribbean ancestry (higher-risk group)"),
                ("Unsure", "I am not sure about my family history"),
            ],
        ),
        "screening_history": (
            "Next, could you share a brief note on your **prior PSA or urinary history** — for example, "
            "whether you have ever had a PSA blood test, or a history of enlarged prostate (BPH), UTIs, or kidney stones?",
            [
                ("Never had a PSA test", "I have never had a PSA blood test"),
                ("Recent PSA test (1–2 yrs)", "I had a PSA test within the last 1–2 years"),
                ("History of BPH / UTIs / stones", "I have a history of enlarged prostate (BPH) or urinary infections"),
                ("Prefer to skip", "Prefer to skip this question"),
            ],
        ),
        "lifestyle": (
            "Thank you for sharing. Are there any **lifestyle or bladder factors** you'd like us to keep in mind "
            "(such as smoking/tobacco, heavy caffeine or evening fluids, alcohol, or physical activity)?",
            [
                ("Non-smoker, active", "Non-smoker, regular exercise, moderate caffeine"),
                ("Current / recent smoker", "I currently smoke"),
                ("High caffeine / evening fluids", "Heavy caffeine or regular alcohol in the evening"),
                ("Low physical activity", "Mostly sedentary lifestyle"),
                ("Prefer to skip", "No specific lifestyle factors to note"),
            ],
        ),
        "symptoms": (
            "Finally, are you currently experiencing any **new or persistent urinary or prostate symptoms**? "
            "(For example: waking up often at night to urinate, weak stream, burning/urgency, blood in urine or semen, pelvic/back pain, or none.)",
            [
                ("No current symptoms", "No current symptoms, just learning about prevention"),
                ("Nighttime urination / weak stream", "I wake up often at night to pee and have a weak urine stream"),
                ("Burning / urgency / frequency", "I have burning when urinating and urinary urgency"),
                ("Blood in urine or semen", "I noticed blood in my urine"),
                ("Pelvic / lower back pain", "I have persistent lower back pain and pelvic discomfort"),
            ],
        ),
    },
    "post_replies": [
        ("Questions for my doctor", "What questions should I ask my GP or urologist?"),
        ("PSA test & screening ages", "Explain PSA blood tests and when to start prostate screening"),
        ("BPH vs prostate cancer", "What is the difference between enlarged prostate (BPH) and prostate cancer?"),
        ("Blood in urine & bladder health", "Why should blood in urine be checked and what are bladder warning signs?"),
    ],
    "risk": {
        "low": (
            "Routine Preventive Awareness",
            "Based on what you shared, no high-priority warning signs were identified. Knowing your baseline "
            "urinary health and discussing age-appropriate PSA screening with your doctor are great proactive steps.",
        ),
        "moderate": (
            "Follow-Up & Urology Discussion Advised",
            "You shared a few urinary symptoms or background risk factors worth discussing with a GP or "
            "urologist — especially if symptoms are new, bothersome, or persisting.",
        ),
        "high": (
            "Prompt Medical Check Recommended",
            "Some of the symptoms or risk factors you shared deserve a prompt evaluation by a healthcare "
            "professional or urologist. Many benign conditions (such as BPH, UTIs, or stones) can cause similar "
            "symptoms, so getting checked early is the best way to get clarity and peace of mind.",
        ),
    },
    "ui": {
        "subtitle": "Prostate & Urinary Health Early Awareness, Symptom Guidance & Preventive Education",
        "privacy_pill": "🔒 Private · Not Saved",
        "erase_btn": "Erase & Restart",
        "disclaimer_prefix": "Educational awareness only:",
        "disclaimer_body": "UroVivia does not diagnose diseases or replace a doctor. If you cannot urinate or have severe/urgent symptoms, please seek immediate medical care.",
        "step_prefix": "Awareness Check · Step",
        "of": "of",
        "skip_free": "Skip to free Q&A",
        "placeholder": "Share an answer or ask a question about prostate, PSA, BPH, or urinary health…",
        "send": "Send",
        "start_session": "Start a Session",
        "guided_btn": "5-Step Awareness Check",
        "free_btn": "Ask Freely",
        "signal_title": "Awareness Signal",
        "signal_pending": "Pending",
        "signal_headline_default": "Complete the check or share symptoms",
        "signal_summary_default": "As you share age, history, or urinary symptoms, personalized non-diagnostic awareness signals and screening reminders will appear here.",
        "noted_factors": "Noted Factors",
        "screening_notes": "Preventive Screening Notes",
        "guides_title": "Trusted Public-Health Guides",
        "guides_caption": "Curated from NHS, CDC, NIDDK, and American Cancer Society",
        "thinking": "Thinking…",
    },
}


def _make_lang(overrides: Dict) -> Dict:
    """Merge localized overrides onto EN_BASE so every required key is always present."""
    merged = {
        **EN_BASE,
        **overrides,
        "steps": {**EN_BASE["steps"], **overrides.get("steps", {})},
        "risk": {**EN_BASE["risk"], **overrides.get("risk", {})},
        "ui": {**EN_BASE["ui"], **overrides.get("ui", {})},
    }
    return merged


TRANSLATIONS: Dict[str, Dict] = {
    "en": EN_BASE,
    "es": _make_lang({
        "disclaimer": (
            "Solo información educativa y de concientización — UroVivia no ofrece diagnósticos médicos, "
            "recetas ni planes de tratamiento. Consulta siempre a un profesional de la salud o urólogo."
        ),
        "emergency": (
            "**Por favor busca atención médica inmediata.**\n\n"
            "Los síntomas que describes — como no poder orinar en absoluto (retención urinaria aguda), "
            "coágulos abundantes de sangre en la orina, fiebre alta con escalofríos y dolor lumbar/urinario, "
            "dolor testicular repentino intenso o desmayos — requieren evaluación médica urgente.\n\n"
            "- Llama a tu número local de emergencias (p. ej., **911** o **112**) o acude a urgencias de inmediato.\n"
            "- Avisa a alguien cercano para que pueda ayudarte.\n\n"
            "UroVivia no puede brindar atención médica de emergencia."
        ),
        "greeting_guided": (
            "Hola y bienvenido a **UroVivia**, tu asistente de concientización en salud prostática y urinaria.\n\n"
            "Puedo guiarte en un breve **chequeo privado de 5 preguntas** sobre edad, antecedentes familiares, "
            "historial de PSA/urinario, estilo de vida y síntomas, para ofrecerte orientación preventiva y recursos confiables.\n\n"
            "*Tu sesión permanece solo en memoria temporal y nunca se guarda en disco. Solo brindo educación en salud, no diagnósticos médicos.*"
        ),
        "greeting_free": (
            "Hola y bienvenido a **UroVivia**, tu asistente de concientización en salud prostática y urinaria.\n\n"
            "Pregúntame lo que necesites sobre **cáncer de próstata, prueba de PSA, próstata agrandada (HPB), salud vesical y urinaria o prostatitis**."
        ),
        "steps": {
            "age": (
                "Primero, ¿cuál es tu **edad** (o rango de edad)? Esto ayuda a adaptar la orientación sobre pruebas de PSA.",
                [("Menor de 40", "Tengo 34 años"), ("40–44", "Tengo 42 años"), ("45–49", "Tengo 47 años"), ("50–69", "Tengo 58 años"), ("70+", "Tengo 73 años")],
            ),
            "family_history": (
                "Gracias. ¿Tienes **antecedentes familiares o genéticos** de cáncer de próstata o vejiga (padre/hermano, BRCA2, síndrome de Lynch o ascendencia africana/caribeña)?",
                [
                    ("Sin antecedentes conocidos", "No tengo antecedentes familiares conocidos"),
                    ("Padre/hermano con cáncer de próstata", "Mi padre o hermano tuvo cáncer de próstata"),
                    ("BRCA / síndrome de Lynch", "Antecedentes de BRCA2 o síndrome de Lynch"),
                    ("No estoy seguro", "No estoy seguro de mis antecedentes familiares"),
                ],
            ),
            "screening_history": (
                "¿Podrías contarnos brevemente tu **historial de PSA o salud urinaria** (si te has hecho una prueba de PSA o has tenido HPB, infecciones urinarias o cálculos)?",
                [
                    ("Nunca me he hecho PSA", "Nunca me he hecho una prueba de PSA"),
                    ("PSA reciente (1–2 años)", "Me hice una prueba de PSA en los últimos 1–2 años"),
                    ("Historial de HPB / ITU", "Tengo antecedentes de próstata agrandada o infecciones urinarias"),
                    ("Prefiero omitir", "Prefiero omitir esta pregunta"),
                ],
            ),
            "lifestyle": (
                "¿Hay algún **factor de estilo de vida** relevante (como fumar, mucha cafeína/alcohol por la noche o poca actividad física)?",
                [
                    ("No fumador, activo", "No fumo, hago ejercicio regularmente"),
                    ("Fumador actual o reciente", "Actualmente fumo"),
                    ("Mucha cafeína / alcohol", "Consumo mucha cafeína o alcohol por la noche"),
                    ("Prefiero omitir", "Sin factores específicos que mencionar"),
                ],
            ),
            "symptoms": (
                "Por último, ¿presentas algún **síntoma urinario o prostático nuevo o persistente** (orinar de noche, chorro débil, ardor, sangre en la orina o dolor lumbar/pélvico)?",
                [
                    ("Sin síntomas actuales", "Sin síntomas actuales, solo prevención"),
                    ("Orinar de noche / chorro débil", "Me levanto a orinar de noche y tengo chorro débil"),
                    ("Ardor / urgencia urinaria", "Tengo ardor al orinar y urgencia urinaria"),
                    ("Sangre en la orina", "Noté sangre en la orina"),
                    ("Dolor lumbar / pélvico", "Tengo dolor persistente de espalda baja"),
                ],
            ),
        },
        "risk": {
            "low": ("Concientización Preventiva de Rutina", "No se identificaron señales de alerta prioritarias. Mantener chequeos preventivos y conocer la salud urinaria es una excelente práctica."),
            "moderate": ("Seguimiento y Consulta Recomendados", "Compartiste algunos síntomas o factores que conviene comentar con un médico o urólogo, especialmente si persisten."),
            "high": ("Consulta Médica Pronta Recomendada", "Algunos síntomas o factores compartidos merecen una evaluación pronta por un médico o urólogo. Muchas afecciones benignas causan síntomas similares."),
        },
        "ui": {
            "subtitle": "Concientización Temprana en Salud Prostática y Urinaria",
            "privacy_pill": "🔒 Privado · No Guardado",
            "erase_btn": "Borrar y Reiniciar",
            "disclaimer_prefix": "Solo concientización educativa:",
            "disclaimer_body": "UroVivia no diagnostica enfermedades ni reemplaza a un médico. Si no puedes orinar o tienes síntomas graves, busca atención urgente.",
            "step_prefix": "Chequeo · Paso",
            "of": "de",
            "skip_free": "Ir a preguntas libres",
            "placeholder": "Comparte una respuesta o pregunta sobre próstata, PSA, HPB o salud urinaria…",
            "send": "Enviar",
            "start_session": "Iniciar Sesión",
            "guided_btn": "Chequeo de 5 Pasos",
            "free_btn": "Preguntar Libremente",
            "signal_title": "Señal de Concientización",
            "signal_pending": "Pendiente",
            "guides_title": "Guías Confiables de Salud Pública",
            "thinking": "Pensando…",
        },
    }),
    "fr": _make_lang({
        "disclaimer": (
            "Sensibilisation éducative uniquement — UroVivia ne fournit pas de diagnostics médicaux, "
            "d'ordonnances ni de plans de traitement. Consultez toujours un professionnel de santé ou un urologue."
        ),
        "emergency": (
            "**Veuillez consulter immédiatement un service d'urgence.**\n\n"
            "Des symptômes tels que l'impossibilité totale d'uriner (rétention urinaire aiguë), des caillots de sang "
            "importants dans les urines, une forte fièvre avec frissons et douleurs lombaires, ou une douleur testiculaire "
            "brutale nécessitent une prise en charge urgente (**15**, **112** ou **911**)."
        ),
        "greeting_guided": (
            "Bonjour et bienvenue sur **UroVivia**, votre assistant de sensibilisation à la santé prostatique et urinaire.\n\n"
            "Je peux vous guider à travers un **bilan privé en 5 questions** (âge, antécédents familiaux, historique PSA/urinaire, mode de vie et symptômes).\n\n"
            "*Votre session reste uniquement en mémoire temporaire et n'est jamais enregistrée sur disque.*"
        ),
        "greeting_free": (
            "Bonjour et bienvenue sur **UroVivia**. Posez vos questions sur le **cancer de la prostate, le test PSA, "
            "l'hypertrophie bénigne de la prostate (HBP), la santé vésicale et urinaire ou la prostatite**."
        ),
        "risk": {
            "low": ("Sensibilisation Préventive de Routine", "Aucun signal d'alerte prioritaire détecté. Discuter du dépistage adapté à votre âge avec votre médecin reste une bonne démarche."),
            "moderate": ("Suivi et Discussion Médicale Conseillés", "Certains symptômes urinaires ou facteurs de risque méritent d'être abordés avec un médecin ou un urologue."),
            "high": ("Consultation Médicale Rapide Recommandée", "Certains symptômes signalés méritent une évaluation rapide par un médecin ou un urologue. De nombreuses causes bénignes existent."),
        },
        "ui": {
            "subtitle": "Sensibilisation et Éducation en Santé Prostatique & Urinaire",
            "privacy_pill": "🔒 Privé · Non Enregistré",
            "erase_btn": "Effacer & Recommencer",
            "disclaimer_prefix": "Éducation uniquement :",
            "send": "Envoyer",
            "guided_btn": "Bilan en 5 Étapes",
            "free_btn": "Question Libre",
            "signal_title": "Signal de Sensibilisation",
            "guides_title": "Guides Officiels de Santé Publique",
            "thinking": "Réflexion…",
        },
    }),
    "pt": _make_lang({
        "disclaimer": (
            "Apenas conscientização educacional — o UroVivia não fornece diagnósticos médicos nem prescrições. "
            "Consulte sempre um médico ou urologista."
        ),
        "greeting_guided": (
            "Olá e bem-vindo ao **UroVivia**, seu assistente de conscientização em saúde da próstata e urinária.\n\n"
            "Posso guiá-lo em uma **verificação privada de 5 perguntas** sobre idade, histórico familiar, PSA, estilo de vida e sintomas."
        ),
        "greeting_free": (
            "Olá e bem-vindo ao **UroVivia**. Pergunte sobre **câncer de próstata, exame de PSA, próstata aumentada (HPB), "
            "saúde da bexiga e trato urinário ou prostatite**."
        ),
        "risk": {
            "low": ("Conscientização Preventiva de Rotina", "Nenhum sinal de alerta prioritário identificado. Converse com seu médico sobre exames preventivos adequados à sua idade."),
            "moderate": ("Acompanhamento Médico Recomendado", "Você relatou sintomas urinários ou fatores de risco que valem uma conversa com um médico ou urologista."),
            "high": ("Avaliação Médica Rápida Recomendada", "Alguns sintomas relatados merecem avaliação rápida por um médico ou urologista. Muitas condições benignas causam sintomas semelhantes."),
        },
        "ui": {
            "subtitle": "Conscientização e Educação em Saúde da Próstata e Urinária",
            "privacy_pill": "🔒 Privado · Não Salvo",
            "erase_btn": "Apagar e Reiniciar",
            "send": "Enviar",
            "guided_btn": "Check-up em 5 Passos",
            "free_btn": "Perguntar Livremente",
            "thinking": "Pensando…",
        },
    }),
    "it": _make_lang({
        "disclaimer": (
            "Solo informazione educativa — UroVivia non fornisce diagnosi mediche né prescrizioni. "
            "Consulta sempre un medico o un urologo."
        ),
        "greeting_guided": (
            "Ciao e benvenuto su **UroVivia**, il tuo assistente per la consapevolezza sulla salute prostatica e urinaria.\n\n"
            "Possiamo completare un **controllo privato in 5 domande** su età, storia familiare, PSA, stile di vita e sintomi."
        ),
        "greeting_free": (
            "Ciao e benvenuto su **UroVivia**. Chiedi informazioni su **prostata, test PSA, ipertrofia prostatica benigna (IPB), "
            "salute della vescica e delle vie urinarie o prostatite**."
        ),
        "risk": {
            "low": ("Consapevolezza Preventiva di Routine", "Non sono emersi segnali di allerta prioritari. Parla con il medico degli esami preventivi adatti alla tua età."),
            "moderate": ("Consigliato Colloquio con il Medico", "Hai indicato alcuni sintomi o fattori di rischio utili da discutere con il medico di base o l'urologo."),
            "high": ("Valutazione Medica Tempestiva Consigliata", "Alcuni sintomi segnalati meritano una valutazione medica tempestiva. Molte condizioni benigne possono causare sintomi simili."),
        },
        "ui": {
            "subtitle": "Consapevolezza e Prevenzione per la Salute Prostatica e Urinaria",
            "privacy_pill": "🔒 Privato · Non Salvato",
            "erase_btn": "Cancella e Ricomincia",
            "send": "Invia",
            "thinking": "Elaborazione…",
        },
    }),
    "de": _make_lang({
        "disclaimer": (
            "Nur zur gesundheitlichen Aufklärung — UroVivia stellt keine medizinischen Diagnosen und ersetzt "
            "keine ärztliche oder urologische Beratung."
        ),
        "greeting_guided": (
            "Hallo und willkommen bei **UroVivia**, Ihrem Assistenten für Prostata- und Harnwegsgesundheit.\n\n"
            "Ich führe Sie gerne durch einen **privaten 5-Fragen-Check** zu Alter, Familiengeschichte, PSA-Historie, Lebensstil und Beschwerden."
        ),
        "greeting_free": (
            "Hallo und willkommen bei **UroVivia**. Stellen Sie Fragen zu **Prostatakrebs-Früherkennung, PSA-Test, "
            "gutartiger Prostatavergrößerung (BPH), Blasengesundheit oder Prostatitis**."
        ),
        "risk": {
            "low": ("Routine-Vorsorgebewusstsein", "Keine dringenden Warnsignale erkannt. Besprechen Sie altersgerechte Vorsorgeuntersuchungen mit Ihrer Ärztin oder Ihrem Arzt."),
            "moderate": ("Ärztliches Gespräch Empfohlen", "Einige Angaben oder Harnwegsbeschwerden sollten bei Gelegenheit ärztlich oder urologisch besprochen werden."),
            "high": ("Zeitnahe Ärztliche Abklärung Empfohlen", "Einige genannte Symptome sollten zeitnah ärztlich oder urologisch abgeklärt werden. Auch gutartige Ursachen sind häufig."),
        },
        "ui": {
            "subtitle": "Aufklärung & Prävention für Prostata- und Harnwegsgesundheit",
            "privacy_pill": "🔒 Privat · Nicht Gespeichert",
            "erase_btn": "Löschen & Neu Starten",
            "send": "Senden",
            "thinking": "Denke nach…",
        },
    }),
    "sr": _make_lang({
        "disclaimer": (
            "Samo za zdravstvenu edukaciju — UroVivia ne postavlja medicinske dijagnoze niti propisuje terapiju. "
            "Uvek se konsultujte sa lekarom ili urologom."
        ),
        "greeting_guided": (
            "Zdravo i dobrodošli u **UroVivia**, vašeg asistenta za svest o zdravlju prostate i mokraćnih puteva.\n\n"
            "Mogu vas provesti kroz kratku, privatnu **proveru od 5 pitanja** (godine, porodična istorija, PSA/urinarni podaci, stil života i simptomi)."
        ),
        "greeting_free": (
            "Zdravo i dobrodošli u **UroVivia**. Pitajte sve o **zdravlju prostate, PSA testu, uvećanoj prostati (BPH), "
            "zdravlju mokraćne bešike ili prostatitisu**."
        ),
        "risk": {
            "low": ("Rutinska Preventivna Svest", "Nisu uočeni hitni znaci upozorenja. Redovni preventivni pregledi i razgovor sa lekarom su odličan korak."),
            "moderate": ("Savetuje se Konsultacija sa Lekarom", "Naveli ste simptome ili faktore rizika o kojima vredi razgovarati sa lekarom opšte prakse ili urologom."),
            "high": ("Preporučen Skoriji Lekarski Pregled", "Neki od navedenih simptoma zaslužuju skoriju proveru kod lekara ili urologa. Mnoga benigna stanja mogu izazvati slične tegobe."),
        },
        "ui": {
            "subtitle": "Rana Svest i Edukacija o Zdravlju Prostate i Mokraćnih Puteva",
            "privacy_pill": "🔒 Privatno · Ne Čuva Se",
            "erase_btn": "Obriši i Počni Ponovo",
            "send": "Pošalji",
            "thinking": "Razmišljam…",
        },
    }),
    "ar": _make_lang({
        "disclaimer": (
            "للتوعية الصحية التعليمية فقط — لا يقدم UroVivia تشخيصًا طبيًا أو وصفات علاجية. "
            "يرجى استشارة طبيب أو اختصاصي مسالك بولية دائمًا."
        ),
        "emergency": (
            "**يرجى طلب الرعاية الطبية الفورية.**\n\n"
            "الأعراض مثل عدم القدرة التامة على التبول (احتباس البول الحاد)، أو جلطات دموية غزيرة في البول، "
            "أو حمى شديدة مع قشعريرة وألم في الخاصرة، تتطلب تقييمًا طارئًا فورًا (**911** أو **999** أو **112**)."
        ),
        "greeting_guided": (
            "مرحبًا بك في **UroVivia**، مساعدك للتوعية بصحة البروستاتا والمسالك البولية.\n\n"
            "يمكنني إرشادك عبر **فحص توعوي خاص من 5 أسئلة** حول العمر والتاريخ العائلي وفحص PSA ونمط الحياة والأعراض."
        ),
        "greeting_free": (
            "مرحبًا بك في **UroVivia**. اسألني أي شيء عن **صحة البروستاتا، فحص PSA، تضخم البروستاتا الحميد، "
            "صحة المثانة والمسالك البولية، أو التهاب البروستاتا**."
        ),
        "risk": {
            "low": ("توعية وقائية روتينية", "لم تُرصد علامات إنذار عاجلة. المتابعة الوقائية ومناقشة فحص PSA حسب العمر خطوة ممتازة."),
            "moderate": ("يُنصح بالمتابعة الطبية", "ذكرت بعض الأعراض البولية أو عوامل الخطر التي تستحق مناقشتها مع طبيب أو اختصاصي مسالك بولية."),
            "high": ("يُنصح بفحص طبي عاجل", "بعض الأعراض المذكورة تستحق تقييمًا طبيًا سريعًا. كثير من الحالات الحميدة تسبب أعراضًا مشابهة، والفحص المبكر يمنحك الطمأنينة."),
        },
        "ui": {
            "subtitle": "التوعية المبكرة والإرشاد حول صحة البروستاتا والمسالك البولية",
            "privacy_pill": "🔒 خاص · غير محفوظ",
            "erase_btn": "مسح وإعادة البدء",
            "send": "إرسال",
            "guided_btn": "فحص توعوي من 5 خطوات",
            "free_btn": "اسأل بحرية",
            "signal_title": "مؤشر التوعية",
            "thinking": "جارٍ التفكير…",
        },
    }),
    "ja": _make_lang({
        "disclaimer": (
            "健康啓発・教育目的のみ — UroViviaは医療診断や処方を行いません。気になる症状がある場合は必ず医師・泌尿器科医にご相談ください。"
        ),
        "greeting_guided": (
            "**UroVivia**（前立腺・泌尿器の健康啓発アシスタント）へようこそ。\n\n"
            "年齢、家族歴、PSA検査歴、生活習慣、症状に関する**5つのプライベートな質問**で、検診の目安と信頼できる公的情報をご案内します。"
        ),
        "greeting_free": (
            "**UroVivia**へようこそ。**前立腺がん検診（PSA検査）、前立腺肥大症、膀胱・排尿の悩み、前立腺炎**について何でもご質問ください。"
        ),
        "risk": {
            "low": ("定期的な予防意識", "緊急性の高いサインは見当たりませんでした。年齢に応じたPSA検診の相談が大切です。"),
            "moderate": ("医師・泌尿器科への相談を推奨", "気になる排尿症状や背景因子があります。かかりつけ医または泌尿器科での相談をおすすめします。"),
            "high": ("早めの受診を推奨", "お伝えいただいた症状は、医師または泌尿器科での早めの評価が望まれます。良性の原因も多くありますが、早めの確認が安心につながります。"),
        },
        "ui": {
            "subtitle": "前立腺・泌尿器の早期啓発・症状ガイド・予防教育",
            "privacy_pill": "🔒 非保存・プライバシー保護",
            "erase_btn": "消去してやり直す",
            "send": "送信",
            "thinking": "考えています…",
        },
    }),
    "hi": _make_lang({
        "disclaimer": (
            "केवल स्वास्थ्य जागरूकता के लिए — UroVivia कोई चिकित्सीय निदान या दवा नहीं देता। कृपया डॉक्टर या यूरोलॉजिस्ट से सलाह लें।"
        ),
        "greeting_guided": (
            "**UroVivia** (प्रोस्टेट और मूत्र स्वास्थ्य जागरूकता सहायक) में आपका स्वागत है।\n\n"
            "मैं आपसे **5 संक्षिप्त, निजी प्रश्न** पूछकर स्क्रीनिंग मार्गदर्शन और विश्वसनीय जानकारी साझा कर सकता हूँ।"
        ),
        "greeting_free": (
            "**UroVivia** में आपका स्वागत है। **प्रोस्टेट स्वास्थ्य, PSA टेस्ट, बढ़ी हुई प्रोस्टेट (BPH), या मूत्र संबंधी लक्षणों** के बारे में कुछ भी पूछें।"
        ),
        "risk": {
            "low": ("नियमित निवारक जागरूकता", "कोई उच्च-प्राथमिकता चेतावनी संकेत नहीं मिला। उम्र के अनुसार PSA जांच के बारे में डॉक्टर से बात करें।"),
            "moderate": ("डॉक्टर से परामर्श की सलाह", "आपने कुछ लक्षण या जोखिम कारक बताए हैं जिन पर डॉक्टर या यूरोलॉजिस्ट से चर्चा करना उपयोगी है।"),
            "high": ("शीघ्र चिकित्सीय जांच की सिफारिश", "बताए गए कुछ लक्षणों के लिए डॉक्टर या यूरोलॉजिस्ट से शीघ्र जांच कराना उचित है। कई गैर-कैंसर कारण भी ऐसे लक्षण दे सकते हैं।"),
        },
        "ui": {
            "subtitle": "प्रोस्टेट और मूत्र स्वास्थ्य जागरूकता एवं मार्गदर्शन",
            "privacy_pill": "🔒 निजी · सहेजा नहीं गया",
            "erase_btn": "मिटाएं और फिर शुरू करें",
            "send": "भेजें",
            "thinking": "सोच रहा है…",
        },
    }),
    "el": _make_lang({
        "disclaimer": (
            "Μόνο για εκπαιδευτική ενημέρωση — το UroVivia δεν παρέχει ιατρική διάγνωση. Συμβουλευτείτε πάντα γιατρό ή ουρολόγο."
        ),
        "greeting_guided": (
            "Καλώς ήρθατε στο **UroVivia**, τον βοηθό ενημέρωσης για την υγεία του προστάτη και του ουροποιητικού.\n\n"
            "Μπορώ να σας καθοδηγήσω σε έναν **ιδιωτικό έλεγχο 5 ερωτήσεων** για προληπτική ενημέρωση."
        ),
        "greeting_free": (
            "Καλώς ήρθατε στο **UroVivia**. Ρωτήστε ό,τι θέλετε για τον **προστάτη, την εξέταση PSA, την υπερπλασία προστάτη ή την υγεία της ουροδόχου κύστης**."
        ),
        "risk": {
            "low": ("Τακτική Προληπτική Ενημέρωση", "Δεν εντοπίστηκαν επείγοντα προειδοποιητικά σημεία. Συζητήστε τον προληπτικό έλεγχο με τον γιατρό σας."),
            "moderate": ("Συνιστάται Συζήτηση με Γιατρό", "Αναφέρατε ορισμένα ουρολογικά συμπτώματα ή παράγοντες που αξίζει να συζητήσετε με γιατρό ή ουρολόγο."),
            "high": ("Συνιστάται Έγκαιρος Ιατρικός Έλεγχος", "Ορισμένα από τα συμπτώματα που αναφέρατε αξίζουν έγκαιρη αξιολόγηση από γιατρό ή ουρολόγο."),
        },
        "ui": {
            "subtitle": "Ενημέρωση & Πρόληψη για την Υγεία Προστάτη και Ουροποιητικού",
            "privacy_pill": "🔒 Ιδιωτικό · Δεν Αποθηκεύεται",
            "erase_btn": "Διαγραφή & Επανεκκίνηση",
            "send": "Αποστολή",
            "thinking": "Σκέψη…",
        },
    }),
    "tr": _make_lang({
        "disclaimer": (
            "Yalnızca eğitim ve farkındalık amaçlıdır — UroVivia tıbbi tanı koymaz. Lütfen bir doktora veya üroloğa danışın."
        ),
        "greeting_guided": (
            "**UroVivia** Prostat ve İdrar Yolu Sağlığı Farkındalık Asistanına hoş geldiniz.\n\n"
            "Yaş, aile öyküsü, PSA geçmişi, yaşam tarzı ve belirtiler hakkında **5 soruluk gizli bir farkındalık kontrolü** yapabiliriz."
        ),
        "greeting_free": (
            "**UroVivia**'ya hoş geldiniz. **Prostat sağlığı, PSA testi, iyi huylu prostat büyümesi (BPH) veya idrar yolu belirtileri** hakkında soru sorabilirsiniz."
        ),
        "risk": {
            "low": ("Rutin Koruyucu Farkındalık", "Öncelikli bir uyarı işareti saptanmadı. Yaşa uygun PSA taraması hakkında doktorunuzla görüşmeniz faydalıdır."),
            "moderate": ("Doktor Görüşmesi Önerilir", "Paylaştığınız bazı idrar yolu belirtileri veya risk faktörleri bir doktor veya ürologla görüşmeye değerdir."),
            "high": ("Kısa Sürede Tıbbi Değerlendirme Önerilir", "Belirttiğiniz bazı bulguların bir doktor veya ürolog tarafından gecikmeden değerlendirilmesi önerilir."),
        },
        "ui": {
            "subtitle": "Prostat ve İdrar Yolu Sağlığı Farkındalık ve Eğitim Rehberi",
            "privacy_pill": "🔒 Gizli · Kaydedilmez",
            "erase_btn": "Sil ve Yeniden Başla",
            "send": "Gönder",
            "thinking": "Düşünüyor…",
        },
    }),
    "ur": _make_lang({
        "disclaimer": (
            "صرف تعلیمی آگاہی کے لیے — UroVivia طبی تشخیص فراہم نہیں کرتا۔ براہ کرم ہمیشہ ڈاکٹر یا یورولوجسٹ سے مشورہ کریں۔"
        ),
        "greeting_guided": (
            "**UroVivia** (پروسٹیٹ اور پیشاب کی صحت کے آگاہی اسسٹنٹ) میں خوش آمدید۔\n\n"
            "ہم عمر، خاندانی تاریخ، PSA، طرز زندگی اور علامات کے بارے میں **5 نجی سوالات** کے ذریعے رہنمائی حاصل کر سکتے ہیں۔"
        ),
        "greeting_free": (
            "**UroVivia** میں خوش آمدید۔ **پروسٹیٹ صحت، PSA ٹیسٹ، بڑھے ہوئے پروسٹیٹ (BPH)، یا پیشاب کی علامات** کے بارے میں کچھ بھی پوچھیں۔"
        ),
        "risk": {
            "low": ("معمول کی حفاظتی آگاہی", "کوئی فوری خطرے کی علامت نہیں ملی۔ عمر کے مطابق PSA ٹیسٹ کے بارے میں ڈاکٹر سے مشورہ کریں۔"),
            "moderate": ("ڈاکٹر سے مشورے کی تجویز", "آپ نے جو علامات یا عوامل بتائے ہیں ان پر ڈاکٹر یا یورولوجسٹ سے بات کرنا مفید ہے۔"),
            "high": ("فوری طبی معائنے کی سفارش", "بیان کردہ بعض علامات کے لیے جلد ڈاکٹر یا یورولوجسٹ سے معائنہ کرانا بہتر ہے۔"),
        },
        "ui": {
            "subtitle": "پروسٹیٹ اور پیشاب کی صحت کی آگاہی اور رہنمائی",
            "privacy_pill": "🔒 نجی · محفوظ نہیں ہوتا",
            "erase_btn": "مٹائیں اور دوبارہ شروع کریں",
            "send": "بھیجیں",
            "thinking": "غور کیا جا رہا ہے…",
        },
    }),
    "id": _make_lang({
        "disclaimer": (
            "Hanya untuk edukasi dan kesadaran kesehatan — UroVivia tidak memberikan diagnosis medis. Selalu konsultasikan dengan dokter atau urolog."
        ),
        "greeting_guided": (
            "Halo dan selamat datang di **UroVivia**, asisten kesadaran kesehatan prostat dan saluran kemih Anda.\n\n"
            "Saya dapat memandu Anda melalui **pemeriksaan kesadaran pribadi 5 pertanyaan** mengenai usia, riwayat keluarga, PSA, gaya hidup, dan gejala."
        ),
        "greeting_free": (
            "Halo dan selamat datang di **UroVivia**. Tanyakan apa saja tentang **kesehatan prostat, tes PSA, pembesaran prostat (BPH), atau kesehatan kandung kemih**."
        ),
        "risk": {
            "low": ("Kesadaran Pencegahan Rutin", "Tidak ditemukan tanda bahaya prioritas tinggi. Diskusikan skrining PSA sesuai usia dengan dokter Anda."),
            "moderate": ("Disarankan Konsultasi Dokter", "Beberapa gejala saluran kemih atau faktor risiko yang Anda sampaikan sebaiknya dibahas bersama dokter atau urolog."),
            "high": ("Disarankan Pemeriksaan Medis Segera", "Beberapa gejala yang Anda sampaikan perlu segera diperiksa oleh dokter atau urolog untuk mendapatkan kepastian."),
        },
        "ui": {
            "subtitle": "Kesadaran Dini & Edukasi Kesehatan Prostat dan Saluran Kemih",
            "privacy_pill": "🔒 Pribadi · Tidak Disimpan",
            "erase_btn": "Hapus & Mulai Ulang",
            "send": "Kirim",
            "thinking": "Memproses…",
        },
    }),
    "ru": _make_lang({
        "disclaimer": (
            "Только для образовательной информации — UroVivia не ставит диагнозы и не назначает лечение. Всегда консультируйтесь с врачом или урологом."
        ),
        "greeting_guided": (
            "Здравствуйте и добро пожаловать в **UroVivia** — ваш помощник по осведомленности о здоровье простаты и мочевыводящих путей.\n\n"
            "Я могу провести для вас краткий **приватный опрос из 5 вопросов** о возрасте, семейном анамнезе, ПСА, образе жизни и симптомах."
        ),
        "greeting_free": (
            "Здравствуйте и добро пожаловать в **UroVivia**. Спросите о **здоровье простаты, анализе ПСА, ДГПЖ, здоровье мочевого пузыря или простатите**."
        ),
        "risk": {
            "low": ("Плановая Профилактическая Осведомленность", "Срочных тревожных признаков не выявлено. Обсуждайте с врачом профилактический скрининг по возрасту."),
            "moderate": ("Рекомендуется Консультация Врача", "Некоторые упомянутые симптомы или факторы риска стоит обсудить с терапевтом или урологом."),
            "high": ("Рекомендуется Своевременный Осмотр Врача", "Некоторые описанные симптомы требуют своевременной оценки врачом или урологом."),
        },
        "ui": {
            "subtitle": "Осведомленность и Профилактика Здоровья Простаты и Мочевыводящих Путей",
            "privacy_pill": "🔒 Приватно · Не Сохраняется",
            "erase_btn": "Очистить и Начать Заново",
            "send": "Отправить",
            "thinking": "Обработка…",
        },
    }),
    "sw": _make_lang({
        "disclaimer": (
            "Kwa elimu na ufahamu wa afya pekee — UroVivia haitoi uchunguzi wa kitabibu. Tafadhali wasiliana na daktari au mtaalamu wa mkojo (urologist)."
        ),
        "greeting_guided": (
            "Habari na karibu **UroVivia**, msaidizi wako wa ufahamu wa afya ya tezi dume na njia ya mkojo.\n\n"
            "Naweza kukuongoza kupitia **maswali 5 ya faragha** kuhusu umri, historia ya familia, kipimo cha PSA, mtindo wa maisha, na dalili."
        ),
        "greeting_free": (
            "Habari na karibu **UroVivia**. Uliza chochote kuhusu **afya ya tezi dume, kipimo cha PSA, kuvimba kwa tezi dume (BPH), au afya ya kibofu na mkojo**."
        ),
        "risk": {
            "low": ("Ufahamu wa Kawaida wa Kinga", "Hakuna dalili za dharura zilizobainika. Zungumza na daktari kuhusu uchunguzi wa kinga kulingana na umri."),
            "moderate": ("Ushauri wa Kufuatilia na Daktari", "Umetaja baadhi ya dalili au sababu zinazofaa kujadiliwa na daktari au mtaalamu wa mkojo."),
            "high": ("Uchunguzi wa Haraka wa Daktari Unapendekezwa", "Baadhi ya dalili ulizotaja zinahitaji tathmini ya mapema kutoka kwa daktari au mtaalamu wa mkojo."),
        },
        "ui": {
            "subtitle": "Ufahamu wa Mapema na Elimu ya Afya ya Tezi Dume na Njia ya Mkojo",
            "privacy_pill": "🔒 Faragha · Haihifadhiwi",
            "erase_btn": "Futa na Anza Upya",
            "send": "Tuma",
            "thinking": "Inafikiria…",
        },
    }),
}


def get_translation(code: str) -> Dict:
    return TRANSLATIONS.get(normalize_language(code), TRANSLATIONS["en"])
