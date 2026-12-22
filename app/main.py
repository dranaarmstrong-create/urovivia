"""FastAPI application entrypoint for UroVivia — Prostate & Urinary Health Support Chatbot."""

from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from app.calendar_export import build_screening_ics
from app.config import get_settings
from app.conversation import ConversationManager
from app.gemini_service import GeminiService
from app.i18n import SUPPORTED_LANGUAGES, TRANSLATIONS, get_language_meta, get_translation, normalize_language
from app.knowledge_base import list_hospital_directory, recommend_articles
from app.models import (
    AwarenessArticle,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    HospitalDirectoryEntry,
    ReportAnalysisResponse,
    StartSessionRequest,
    UrologyTopic,
    VisitPrepRequest,
    VisitPrepResponse,
)

ALLOWED_REPORT_MIMES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp",
}
MAX_REPORT_BYTES = 10 * 1024 * 1024  # 10 MB

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def create_app() -> FastAPI:
    settings = get_settings()
    gemini_service = GeminiService(settings)
    manager = ConversationManager(gemini_service, ttl_minutes=settings.session_ttl_minutes)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Privacy-first, non-diagnostic AI awareness chatbot for prostate cancer, "
            "enlarged prostate (BPH), bladder & urinary tract health, and prostatitis education."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.conversation_manager = manager
    app.state.settings = settings

    @app.get("/api/health")
    def health_check():
        return {
            "status": "ok",
            "mode": gemini_service.active_mode,
            "model": settings.gemini_model,
            "google_search_enabled": settings.enable_google_search,
            "storage": "in-memory-only",
        }

    @app.get("/api/languages")
    def list_languages():
        return {
            "languages": SUPPORTED_LANGUAGES,
            "ui": {code: data["ui"] for code, data in TRANSLATIONS.items()},
        }

    @app.post("/api/sessions", response_model=ChatResponse)
    def start_session(payload: StartSessionRequest = StartSessionRequest()):
        return manager.create_session(
            guided_mode=payload.guided_mode,
            language=payload.language,
        )

    @app.post("/api/chat", response_model=ChatResponse)
    def chat(payload: ChatRequest):
        try:
            return manager.handle_message(
                payload.session_id,
                payload.message,
                language=payload.language,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.delete("/api/sessions/{session_id}")
    def delete_session(session_id: str):
        deleted = manager.delete_session(session_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Session not found.")
        return {"deleted": True, "message": "Your session has been permanently cleared from memory."}

    @app.post("/api/sessions/{session_id}/visit-prep", response_model=VisitPrepResponse)
    def generate_visit_prep(session_id: str, payload: VisitPrepRequest = VisitPrepRequest()):
        try:
            return manager.build_visit_prep(session_id, target_language=payload.target_language)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/sessions/{session_id}/screening-calendar.ics")
    def download_screening_calendar(session_id: str):
        state = manager.get_session(session_id)
        if state is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        ics_content = build_screening_ics(state.profile, state.risk_assessment)
        return Response(
            content=ics_content,
            media_type="text/calendar; charset=utf-8",
            headers={
                "Content-Disposition": 'attachment; filename="urovivia-screening-reminders.ics"'
            },
        )

    @app.post("/api/sessions/{session_id}/analyze-report", response_model=ReportAnalysisResponse)
    async def analyze_report(
        session_id: str,
        file: UploadFile = File(...),
        report_type: str = Form("psa_labs"),
        notes: str = Form(""),
        language: Optional[str] = Form(None),
    ):
        state = manager.get_session(session_id)
        if state is None:
            raise HTTPException(status_code=404, detail="Session not found.")

        mime = (file.content_type or "").lower()
        if mime not in ALLOWED_REPORT_MIMES:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Please upload a PDF, PNG, JPG, or WEBP image.",
            )

        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
        if len(file_bytes) > MAX_REPORT_BYTES:
            raise HTTPException(status_code=413, detail="File too large (maximum 10 MB).")

        lang = normalize_language(language or state.language)
        meta = get_language_meta(lang)
        t = get_translation(lang)
        safe_filename = (file.filename or "urology-report")[:120]

        explanation = gemini_service.analyze_medical_report(
            file_bytes=file_bytes,
            mime_type="image/jpeg" if mime == "image/jpg" else mime,
            filename=safe_filename,
            report_type=report_type,
            notes=notes,
            language=lang,
        )

        state.messages.append(
            ChatMessage(role="user", content=f"[Uploaded {report_type}: {safe_filename}] {notes}".strip())
        )
        state.messages.append(ChatMessage(role="assistant", content=explanation))

        return ReportAnalysisResponse(
            session_id=session_id,
            report_type=report_type,
            filename=safe_filename,
            language=lang,
            rtl=meta["rtl"],
            explanation=explanation,
            disclaimer=t["disclaimer"],
            mode=gemini_service.active_mode,
        )

    @app.get("/api/knowledge/articles", response_model=List[AwarenessArticle])
    def list_articles(
        topic: Optional[UrologyTopic] = Query(default=None),
        q: str = Query(default=""),
        limit: int = Query(default=6, ge=1, le=12),
    ):
        topics = [topic] if topic else None
        return recommend_articles(query=q, topics=topics, limit=limit)

    @app.get("/api/hospitals/directory", response_model=List[HospitalDirectoryEntry])
    def get_hospital_directory(region: str = Query(default="all")):
        return list_hospital_directory(region=region)

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def serve_index():
            return FileResponse(STATIC_DIR / "index.html")

    return app


app = create_app()
