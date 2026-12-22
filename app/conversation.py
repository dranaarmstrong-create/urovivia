"""Privacy-first in-memory session manager & multilingual prostate/urinary awareness workflow."""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple
import uuid

from app.gemini_service import GeminiService
from app.guardrails import (
    build_emergency_response,
    detect_emergency,
)
from app.i18n import get_language_meta, get_translation, normalize_language
from app.knowledge_base import recommend_articles, retrieve_knowledge
from app.models import (
    ChatMessage,
    ChatResponse,
    IntakeStep,
    QuickReply,
    SessionState,
    VisitPrepResponse,
)
from app.risk_engine import (
    evaluate_risk,
    extract_profile_signals,
    get_age_group,
    parse_age_from_text,
)


def _step_prompt(language: str, step: IntakeStep) -> Tuple[str, List[QuickReply]]:
    t = get_translation(language)
    prompt_text, raw_replies = t["steps"][step.value]
    return prompt_text, [QuickReply(label=lbl, value=val) for lbl, val in raw_replies]


def _post_replies(language: str) -> List[QuickReply]:
    t = get_translation(language)
    return [QuickReply(label=lbl, value=val) for lbl, val in t["post_replies"]]


class ConversationManager:
    """In-memory, zero-disk-persistence multilingual session manager."""

    def __init__(self, gemini_service: GeminiService, ttl_minutes: int = 45) -> None:
        self.gemini = gemini_service
        self.ttl = timedelta(minutes=ttl_minutes)
        self._sessions: Dict[str, SessionState] = {}

    def _cleanup_expired(self) -> None:
        now = datetime.now(timezone.utc)
        expired_ids = [
            sid for sid, sess in self._sessions.items()
            if now - sess.updated_at > self.ttl
        ]
        for sid in expired_ids:
            self._sessions.pop(sid, None)

    def create_session(self, guided_mode: bool = True, language: str = "en") -> ChatResponse:
        self._cleanup_expired()
        lang = normalize_language(language)
        meta = get_language_meta(lang)
        t = get_translation(lang)

        session_id = uuid.uuid4().hex
        now = datetime.now(timezone.utc)

        if guided_mode:
            age_prompt, quick_replies = _step_prompt(lang, IntakeStep.AGE)
            greeting = f"{t['greeting_guided']}\n\n{age_prompt}"
            step = IntakeStep.AGE
        else:
            greeting = t["greeting_free"]
            step = IntakeStep.COMPLETED
            quick_replies = _post_replies(lang)

        state = SessionState(
            session_id=session_id,
            language=lang,
            created_at=now,
            updated_at=now,
            intake_step=step,
            guided_mode=guided_mode,
            messages=[ChatMessage(role="assistant", content=greeting)],
        )
        self._sessions[session_id] = state

        return ChatResponse(
            session_id=session_id,
            language=lang,
            rtl=meta["rtl"],
            reply=greeting,
            intake_step=step,
            guided_mode=guided_mode,
            profile=state.profile,
            risk_assessment=None,
            recommended_articles=recommend_articles(limit=2),
            quick_replies=quick_replies,
            mode=self.gemini.active_mode,
            disclaimer=t["disclaimer"],
        )

    def get_session(self, session_id: str) -> Optional[SessionState]:
        self._cleanup_expired()
        return self._sessions.get(session_id)

    def delete_session(self, session_id: str) -> bool:
        """Immediately erase all session data from memory."""
        return self._sessions.pop(session_id, None) is not None

    def handle_message(
        self,
        session_id: str,
        user_message: str,
        language: Optional[str] = None,
    ) -> ChatResponse:
        self._cleanup_expired()
        state = self._sessions.get(session_id)
        if state is None:
            raise KeyError(f"Session '{session_id}' not found or expired.")

        if language:
            state.language = normalize_language(language)
        lang = state.language
        meta = get_language_meta(lang)
        t = get_translation(lang)

        clean_msg = user_message.strip()
        state.messages.append(ChatMessage(role="user", content=clean_msg))
        state.updated_at = datetime.now(timezone.utc)

        # 1. Always check for acute urological/medical emergency symptoms first
        if detect_emergency(clean_msg):
            emergency_reply = build_emergency_response(lang)
            state.messages.append(ChatMessage(role="assistant", content=emergency_reply))
            risk = evaluate_risk(state.profile, latest_text=clean_msg, language=lang)
            state.risk_assessment = risk
            return ChatResponse(
                session_id=state.session_id,
                language=lang,
                rtl=meta["rtl"],
                reply=emergency_reply,
                intake_step=state.intake_step,
                guided_mode=state.guided_mode,
                profile=state.profile,
                risk_assessment=risk,
                recommended_articles=recommend_articles(clean_msg, risk.relevant_topics, limit=3),
                quick_replies=[],
                mode=self.gemini.active_mode,
                disclaimer=t["disclaimer"],
            )

        extract_profile_signals(clean_msg, state.profile)

        # 2. If in guided questionnaire flow, advance step-by-step
        if state.guided_mode and state.intake_step != IntakeStep.COMPLETED:
            return self._advance_guided_intake(state, clean_msg)

        # 3. Free conversational Q&A (post-intake or direct Q&A mode)
        risk = evaluate_risk(state.profile, latest_text=clean_msg, language=lang)
        state.risk_assessment = risk
        kb_entries = retrieve_knowledge(clean_msg, topics=risk.relevant_topics, limit=2)
        articles = recommend_articles(clean_msg, topics=risk.relevant_topics, limit=3)

        reply = self.gemini.generate_reply(
            user_message=clean_msg,
            history=state.messages[:-1],
            profile=state.profile,
            risk=risk,
            kb_entries=kb_entries,
            extra_guidance="Answer the user's question empathetically using the curated urology knowledge base and awareness profile. Do not diagnose.",
            language=lang,
        )

        state.messages.append(ChatMessage(role="assistant", content=reply))
        state.updated_at = datetime.now(timezone.utc)

        return ChatResponse(
            session_id=state.session_id,
            language=lang,
            rtl=meta["rtl"],
            reply=reply,
            intake_step=state.intake_step,
            guided_mode=state.guided_mode,
            profile=state.profile,
            risk_assessment=risk,
            recommended_articles=articles,
            quick_replies=_post_replies(lang),
            mode=self.gemini.active_mode,
            disclaimer=t["disclaimer"],
        )

    def _advance_guided_intake(self, state: SessionState, user_message: str) -> ChatResponse:
        lang = state.language
        meta = get_language_meta(lang)
        t = get_translation(lang)
        current = state.intake_step

        if current == IntakeStep.AGE:
            parsed_age = parse_age_from_text(user_message)
            if parsed_age is not None:
                state.profile.age = parsed_age
                state.profile.age_group = get_age_group(parsed_age)
            else:
                state.profile.age_group = user_message[:40]
            next_step = IntakeStep.FAMILY_HISTORY

        elif current == IntakeStep.FAMILY_HISTORY:
            state.profile.family_history_raw = user_message
            next_step = IntakeStep.SCREENING_HISTORY

        elif current == IntakeStep.SCREENING_HISTORY:
            state.profile.screening_history_raw = user_message
            next_step = IntakeStep.LIFESTYLE

        elif current == IntakeStep.LIFESTYLE:
            state.profile.lifestyle_raw = user_message
            next_step = IntakeStep.SYMPTOMS

        elif current == IntakeStep.SYMPTOMS:
            state.profile.symptoms_raw = user_message
            next_step = IntakeStep.COMPLETED

        else:
            next_step = IntakeStep.COMPLETED

        state.intake_step = next_step

        if next_step != IntakeStep.COMPLETED:
            next_prompt, quick_replies = _step_prompt(lang, next_step)
            state.messages.append(ChatMessage(role="assistant", content=next_prompt))
            return ChatResponse(
                session_id=state.session_id,
                language=lang,
                rtl=meta["rtl"],
                reply=next_prompt,
                intake_step=next_step,
                guided_mode=state.guided_mode,
                profile=state.profile,
                risk_assessment=None,
                recommended_articles=recommend_articles(limit=2),
                quick_replies=quick_replies,
                mode=self.gemini.active_mode,
                disclaimer=t["disclaimer"],
            )

        # Final intake step completed -> run Symptom Analysis & Risk Awareness Engine
        risk = evaluate_risk(state.profile, latest_text=user_message, language=lang)
        state.risk_assessment = risk
        kb_entries = retrieve_knowledge(user_message, topics=risk.relevant_topics, limit=2)
        articles = recommend_articles(user_message, topics=risk.relevant_topics, limit=3)

        extra_guidance = (
            "The user has just completed the 5-step prostate & urinary awareness check. "
            "Warmly summarize their personalized awareness guidance based on the Deterministic Risk Awareness Signal "
            "(Low / Moderate / High), highlight preventive PSA/urinary screening steps, encourage seeing a GP or urologist if appropriate, "
            "remind them this is educational awareness rather than a diagnosis, and invite any follow-up questions."
        )
        reply = self.gemini.generate_reply(
            user_message=user_message,
            history=state.messages[:-1],
            profile=state.profile,
            risk=risk,
            kb_entries=kb_entries,
            extra_guidance=extra_guidance,
            language=lang,
        )

        state.messages.append(ChatMessage(role="assistant", content=reply))
        state.updated_at = datetime.now(timezone.utc)

        return ChatResponse(
            session_id=state.session_id,
            language=lang,
            rtl=meta["rtl"],
            reply=reply,
            intake_step=IntakeStep.COMPLETED,
            guided_mode=state.guided_mode,
            profile=state.profile,
            risk_assessment=risk,
            recommended_articles=articles,
            quick_replies=_post_replies(lang),
            mode=self.gemini.active_mode,
            disclaimer=t["disclaimer"],
        )

    def build_visit_prep(self, session_id: str, target_language: Optional[str] = None) -> VisitPrepResponse:
        """Build a structured, printable Doctor / Urology Visit Prep summary in the chosen language."""
        self._cleanup_expired()
        state = self._sessions.get(session_id)
        if state is None:
            raise KeyError(f"Session '{session_id}' not found or expired.")

        lang = normalize_language(target_language or state.language)
        meta = get_language_meta(lang)
        t = get_translation(lang)

        risk = evaluate_risk(state.profile, language=lang)
        profile_lines: List[str] = []
        if state.profile.age is not None:
            profile_lines.append(f"Age: {state.profile.age} ({state.profile.age_group})")
        elif state.profile.age_group:
            profile_lines.append(f"Age group: {state.profile.age_group}")
        if state.profile.family_history_raw:
            profile_lines.append(f"Family / genetic history: {state.profile.family_history_raw}")
        if state.profile.screening_history_raw:
            profile_lines.append(f"Prior PSA / urinary history: {state.profile.screening_history_raw}")
        if state.profile.lifestyle_raw:
            profile_lines.append(f"Lifestyle: {state.profile.lifestyle_raw}")
        if state.profile.symptoms_raw:
            profile_lines.append(f"Reported symptoms: {state.profile.symptoms_raw}")
        elif state.profile.symptoms:
            profile_lines.append(f"Reported symptoms: {', '.join(state.profile.symptoms)}")
        if not profile_lines:
            profile_lines.append("General preventive prostate & urinary health visit")

        questions = self.gemini.generate_doctor_questions(
            profile=state.profile,
            risk=risk,
            target_language=lang,
        )

        return VisitPrepResponse(
            session_id=state.session_id,
            language=lang,
            language_name=f"{meta['native_name']} ({meta['name']})",
            rtl=meta["rtl"],
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            profile_summary=profile_lines,
            risk_tier=risk.tier.value,
            risk_headline=risk.headline,
            risk_summary=risk.summary,
            screening_notes=risk.screening_recommendations,
            questions_for_doctor=questions,
            disclaimer=t["disclaimer"],
        )
