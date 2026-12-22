"""Google Gemini Interactions API service with privacy-first store=False & Demo Mode fallback."""

import base64
import logging
from typing import List, Optional, Tuple

from app.config import Settings
from app.guardrails import SYSTEM_INSTRUCTION, enforce_non_diagnostic_guardrails
from app.i18n import get_language_meta, get_translation
from app.knowledge_base import KnowledgeEntry, format_knowledge_for_prompt
from app.models import ChatMessage, IntakeProfile, RiskAssessment

logger = logging.getLogger(__name__)


class GeminiService:
    """Wraps google-genai Interactions API with stateless privacy (store=False) and offline demo fallback."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = None
        self._beta_client = None
        if not settings.is_demo_mode:
            try:
                from google import genai  # type: ignore

                self._client = genai.Client(api_key=settings.gemini_api_key)
                self._beta_client = genai.Client(
                    api_key=settings.gemini_api_key,
                    http_options={"api_version": "v1beta"},
                )
            except Exception as exc:  # pragma: no cover - defensive init
                logger.warning("Failed to initialize google-genai client; falling back to demo mode: %s", exc)
                self._client = None
                self._beta_client = None

    @property
    def active_mode(self) -> str:
        return "gemini" if self._client is not None else "demo"

    def _build_prompt(
        self,
        user_message: str,
        history: List[ChatMessage],
        profile: IntakeProfile,
        risk: Optional[RiskAssessment],
        kb_entries: List[KnowledgeEntry],
        extra_guidance: str = "",
    ) -> str:
        sections: List[str] = []

        profile_lines = []
        if profile.age is not None:
            profile_lines.append(f"- Age: {profile.age} ({profile.age_group})")
        if profile.family_history:
            profile_lines.append(f"- Family/genetic history signals: {', '.join(profile.family_history)}")
        elif profile.family_history_raw:
            profile_lines.append(f"- Family history note: {profile.family_history_raw}")
        if profile.screening_history_raw:
            profile_lines.append(f"- Prior PSA / urinary history note: {profile.screening_history_raw}")
        if profile.lifestyle_factors:
            profile_lines.append(f"- Lifestyle signals: {', '.join(profile.lifestyle_factors)}")
        if profile.symptoms:
            profile_lines.append(f"- Reported symptoms: {', '.join(profile.symptoms)}")
        elif profile.symptoms_raw:
            profile_lines.append(f"- Symptom note: {profile.symptoms_raw}")

        if profile_lines:
            sections.append("## User Awareness Profile\n" + "\n".join(profile_lines))

        if risk is not None:
            sections.append(
                f"## Deterministic Risk Awareness Signal\n"
                f"- Tier: {risk.tier.value.upper()} ({risk.headline})\n"
                f"- Summary: {risk.summary}\n"
                f"- Triggered indicators: {', '.join(risk.triggered_indicators) or 'None'}\n"
                f"- Screening recommendations: {'; '.join(risk.screening_recommendations)}"
            )

        kb_text = format_knowledge_for_prompt(kb_entries)
        if kb_text:
            sections.append(f"## Curated Public-Health Knowledge Base\n{kb_text}")

        if extra_guidance:
            sections.append(f"## Response Focus\n{extra_guidance}")

        recent = history[-8:]
        if recent:
            transcript = "\n".join(
                f"{'User' if msg.role == 'user' else 'Assistant'}: {msg.content}"
                for msg in recent
            )
            sections.append(f"## Recent Conversation\n{transcript}")

        sections.append(f"## Latest User Message\n{user_message}")
        return "\n\n".join(sections)

    def generate_reply(
        self,
        user_message: str,
        history: List[ChatMessage],
        profile: IntakeProfile,
        risk: Optional[RiskAssessment],
        kb_entries: List[KnowledgeEntry],
        extra_guidance: str = "",
        language: str = "en",
    ) -> str:
        """Generate a medically safe awareness response via Gemini Interactions API or Demo Mode."""
        lang_meta = get_language_meta(language)
        lang_rule = (
            f"IMPORTANT LANGUAGE REQUIREMENT: Write your entire response naturally, empathetically, "
            f"and clearly in {lang_meta['name']} ({lang_meta['native_name']}). "
            f"Keep all non-diagnostic medical safety guardrails strictly intact."
        )
        if self._client is not None:
            try:
                prompt = self._build_prompt(
                    user_message=user_message,
                    history=history,
                    profile=profile,
                    risk=risk,
                    kb_entries=kb_entries,
                    extra_guidance=f"{extra_guidance}\n{lang_rule}".strip(),
                )
                kwargs = {
                    "model": self.settings.gemini_model,
                    "input": prompt,
                    "system_instruction": f"{SYSTEM_INSTRUCTION}\n\n{lang_rule}",
                    "store": False,
                }
                if self.settings.enable_google_search:
                    kwargs["tools"] = [{"type": "google_search"}]

                interaction = self._client.interactions.create(**kwargs)
                raw_text = (interaction.output_text or "").strip()
                if raw_text:
                    safe_text, _ = enforce_non_diagnostic_guardrails(raw_text)
                    return safe_text
            except Exception as exc:
                logger.warning("Gemini API call failed; using structured fallback response: %s", exc)

        return self._generate_demo_reply(user_message, profile, risk, kb_entries, language=language)

    def _generate_demo_reply(
        self,
        user_message: str,
        profile: IntakeProfile,
        risk: Optional[RiskAssessment],
        kb_entries: List[KnowledgeEntry],
        language: str = "en",
    ) -> str:
        """Structured, empathetic response grounded in the curated KB when running without an API key."""
        t = get_translation(language)
        parts: List[str] = []

        if risk is not None and (risk.triggered_indicators or language != "en"):
            parts.append(f"**{risk.headline}**")
            parts.append(risk.summary)
            if risk.screening_recommendations and language == "en":
                recs = "\n".join(f"- {rec}" for rec in risk.screening_recommendations)
                parts.append(f"**Preventive & Screening Suggestions:**\n{recs}")
        elif kb_entries:
            primary = kb_entries[0]
            signs = "\n".join(f"- {s}" for s in primary.early_warning_signs[:4])
            parts.append(f"Here is helpful educational information about **{primary.title}**:\n\n{primary.summary}")
            parts.append(f"**Key early warning signs to know:**\n{signs}")
            parts.append(f"**Screening guidance:** {primary.screening_guidance}")
        else:
            parts.append(t["greeting_free"])

        parts.append(t["disclaimer"])
        safe_text, _ = enforce_non_diagnostic_guardrails("\n\n".join(parts))
        return safe_text

    def generate_doctor_questions(
        self,
        profile: IntakeProfile,
        risk: Optional[RiskAssessment],
        target_language: str = "en",
    ) -> List[str]:
        """Generate 5 tailored, respectful questions for the user to ask their GP or urologist."""
        lang_meta = get_language_meta(target_language)

        if self._client is not None:
            try:
                details = []
                if profile.age:
                    details.append(f"Age: {profile.age}")
                if profile.family_history_raw:
                    details.append(f"Family/ancestry history: {profile.family_history_raw}")
                if profile.screening_history_raw:
                    details.append(f"Prior PSA/urinary history: {profile.screening_history_raw}")
                if profile.symptoms_raw:
                    details.append(f"Symptoms: {profile.symptoms_raw}")
                if risk:
                    details.append(
                        f"Awareness tier: {risk.tier.value} ({', '.join(risk.triggered_indicators) or 'routine'})"
                    )

                prompt = (
                    f"Based on this non-diagnostic prostate & urinary health awareness profile:\n"
                    f"{chr(10).join('- ' + d for d in details) or '- General preventive prostate & urinary awareness'}\n\n"
                    f"Write exactly 5 short, practical, respectful questions this patient can bring to a GP or "
                    f"urologist appointment. Respond ONLY in {lang_meta['name']} ({lang_meta['native_name']}). "
                    f"Output one question per line with no numbering or extra commentary."
                )
                interaction = self._client.interactions.create(
                    model=self.settings.gemini_model,
                    input=prompt,
                    system_instruction=SYSTEM_INSTRUCTION,
                    store=False,
                )
                raw = (interaction.output_text or "").strip()
                lines = [
                    line.lstrip("-*•0123456789.) ").strip()
                    for line in raw.splitlines()
                    if line.strip()
                ]
                if len(lines) >= 3:
                    return lines[:6]
            except Exception as exc:
                logger.warning("Gemini doctor-questions generation failed; using curated fallback: %s", exc)

        questions = [
            "Based on my age and family history, would you recommend a PSA blood test or other baseline urinary checks now?",
            "Could you review my family history and let me know if earlier prostate screening or genetic counseling makes sense for me?",
        ]
        if profile.symptoms or (profile.symptoms_raw and "no " not in profile.symptoms_raw.lower()):
            questions.append(
                "I have noticed urinary or pelvic symptoms I would like evaluated — would a urinalysis, PSA test, or ultrasound/uroflowmetry help identify the cause?"
            )
            questions.append(
                "Could these symptoms be caused by a benign condition like BPH or a UTI, and what warning signs should prompt earlier follow-up?"
            )
        else:
            questions.append(
                "What early warning signs for prostate, bladder, or urinary tract health should I watch for between routine check-ups?"
            )
        questions.append(
            "What lifestyle adjustments (such as hydration timing, caffeine/alcohol moderation, or smoking cessation) could best support my urinary and prostate health?"
        )
        return questions

    def analyze_medical_report(
        self,
        file_bytes: bytes,
        mime_type: str,
        filename: str,
        report_type: str,
        notes: str = "",
        language: str = "en",
    ) -> str:
        """Explain an uploaded PSA lab, urinalysis, prostate MRI/ultrasound, or biopsy letter in plain language."""
        lang_meta = get_language_meta(language)
        t = get_translation(language)

        report_labels = {
            "psa_labs": "PSA Blood Test / Urinalysis / Kidney Labs",
            "scan_report": "Imaging / Scan Report (Prostate mpMRI, Ultrasound, CT Urogram, Uroflowmetry)",
            "pathology_diagnosis": "Biopsy / Pathology Report (Gleason / Grade Group) or Urology Letter",
            "other": "Medical Document",
        }
        readable_type = report_labels.get(report_type, "Medical Document")

        if self._client is not None:
            try:
                b64 = base64.b64encode(file_bytes).decode("utf-8")
                content_type = "document" if mime_type == "application/pdf" else "image"
                prompt = (
                    f"The user uploaded a **{readable_type}** (`{filename}`) for plain-language educational explanation.\n"
                    f"User's question or note: {notes.strip() or 'Please explain this report clearly in plain language.'}\n\n"
                    f"STRICT INSTRUCTIONS:\n"
                    f"1. Respond ONLY in {lang_meta['name']} ({lang_meta['native_name']}).\n"
                    f"2. NEVER diagnose cancer or any new condition, NEVER rule out cancer definitively, and NEVER prescribe treatment.\n"
                    f"3. Structure your response cleanly with:\n"
                    f"   - **Plain-Language Overview**: What this type of urology/lab report measures or shows.\n"
                    f"   - **Key Terms & Highlighted Values**: Explain any abbreviations (such as Total PSA, Free/Total PSA %, PSA density, PI-RADS 1–5, Gleason score / Grade Group, eGFR, RBC/WBC in urinalysis) in calm, plain language.\n"
                    f"   - **Questions to Ask Your Doctor**: 3–5 specific, practical questions to bring to a GP or urologist.\n"
                    f"4. Remind the user gently that only their doctor can interpret results in the context of their full medical history."
                )

                interaction = self._client.interactions.create(
                    model=self.settings.gemini_model,
                    input=[
                        {"type": content_type, "mime_type": mime_type, "data": b64},
                        {"type": "text", "text": prompt},
                    ],
                    system_instruction=SYSTEM_INSTRUCTION,
                    store=False,
                )
                raw = (interaction.output_text or "").strip()
                if raw:
                    safe_text, _ = enforce_non_diagnostic_guardrails(raw)
                    return safe_text
            except Exception as exc:
                logger.warning("Gemini multimodal report analysis failed; using structured fallback: %s", exc)

        fallback = (
            f"**Plain-Language Guide — {readable_type}** (`{filename}`)\n\n"
            f"Your file was processed strictly in temporary memory and immediately discarded (never saved on our server). "
            f"Here is how to review a **{readable_type}** with your doctor or urologist:\n\n"
            f"- **Look for key markers and summary impressions:** On blood/urine reports, check **Total PSA** (and Free/Total PSA ratio if included), kidney markers (creatinine/eGFR), and urinalysis lines (RBC/blood, WBC/leukocytes, nitrites). "
            f"On imaging reports (prostate mpMRI, ultrasound, CT), read the **Impression / Conclusion** section and any **PI-RADS** score (1–5) or prostate volume (in cc/mL).\n"
            f"- **Context matters:** Many benign (non-cancerous) conditions — such as an enlarged prostate (BPH), prostatitis, a recent UTI, recent ejaculation, or cycling — can temporarily raise PSA or cause urinary findings.\n"
            f"- **Questions to ask your doctor or urologist:**\n"
            f"  - What do my PSA level, trend over time, or imaging findings mean in the context of my age and prostate size?\n"
            f"  - Should we repeat a lab test, check a urinalysis, or consider a prostate MRI or urology referral?\n"
            f"  - How soon should we review next steps together?\n\n"
            f"{t['disclaimer']}"
        )
        safe_text, _ = enforce_non_diagnostic_guardrails(fallback)
        return safe_text

    def synthesize_speech(
        self,
        text: str,
        voice: Optional[str] = None,
    ) -> Optional[Tuple[bytes, str]]:
        """Synthesize warm, natural human speech via Gemini 3.8 TTS (store=False, privacy-first)."""
        if self._beta_client is None:
            return None

        allowed_voices = {"Sulafat", "Vindemiatrix", "Achernar", "Gacrux", "Despina", "Aoede", "Kore", "Charon", "Puck"}
        chosen_voice = voice if voice in allowed_voices else self.settings.gemini_tts_voice
        clean_text = text.strip()[:2200]
        if not clean_text:
            return None

        try:
            interaction = self._beta_client.interactions.create(
                model=self.settings.gemini_tts_model,
                input=[
                    {
                        "type": "user_input",
                        "content": [
                            {
                                "type": "text",
                                "text": clean_text,
                                "annotations": [
                                    {
                                        "type": "speech_metadata",
                                        "style": "warm, gentle, unhurried, and reassuring bedside manner",
                                    }
                                ],
                            }
                        ],
                    }
                ],
                response_format={"type": "audio"},
                generation_config={
                    "speech_config": [
                        {"voice": chosen_voice},
                    ]
                },
                store=False,
            )
            audio = getattr(interaction, "output_audio", None)
            if audio and getattr(audio, "data", None):
                mime = getattr(audio, "mime_type", None) or "audio/wav"
                return base64.b64decode(audio.data), mime
        except Exception as exc:
            logger.warning("Gemini TTS synthesis failed: %s", exc)
        return None
