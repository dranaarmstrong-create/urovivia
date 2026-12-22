# UroVivia — Prostate & Urinary Health Support & Awareness Chatbot

An AI-powered, privacy-first, non-diagnostic conversational web app designed to provide **early awareness, symptom guidance, preventive screening education (PSA shared decision-making), and curated public-health resources** for prostate and urinary health:

- **Prostate Cancer Awareness & PSA Screening**
- **Enlarged Prostate (BPH) & Lower Urinary Tract Symptoms (LUTS)**
- **Bladder & Urinary Tract Health** (hematuria / blood in urine, UTIs, overactive bladder, bladder cancer awareness)
- **Prostatitis, Pelvic Pain & Kidney / Urinary Stones**

> **Medical Disclaimer:** This application provides health awareness and education only. It does **not** diagnose diseases, rule out cancer, or replace consultation with a qualified healthcare professional or urologist.

---

## Features & Architecture

- **Frontend (`static/`)**: Calm, responsive web chat UI in a Slate Navy & Ocean Teal palette with a 5-step guided awareness check, quick-reply chips, live Low/Moderate/High awareness signal card, trusted public-health resource links, voice input/read-aloud, Doctor/Urology Visit Prep (printable PDF + language translation), `.ics` screening reminder export, PIN-encrypted on-device Health Journal (AES-GCM-256), and white-label clinic embed widget (`static/widget.js`).
- **Backend (`app/main.py`, `app/conversation.py`)**: FastAPI REST service with privacy-first **in-memory-only** sessions (auto-expiring TTL, zero disk persistence, one-click Erase & Restart).
- **AI Conversational Layer (`app/gemini_service.py`)**: Powered by the official `google-genai` Interactions API (`gemini-4-hydrogen`, `store=False` for privacy, optional Google Search grounding, multimodal PSA/urinalysis/MRI/biopsy report explainer) with an automatic **Local Demo Mode** fallback when `GEMINI_API_KEY` is not set.
- **Symptom Awareness & Rules Engine (`app/risk_engine.py`)**: Deterministic evaluation of age, family/genetic/ancestry history, prior PSA/urinary history, lifestyle factors (including smoking), and urinary symptoms into Low / Moderate / High awareness guidance tiers.
- **Curated Knowledge Base (`app/knowledge_base.py`)**: Public-health awareness summaries and vetted links from NHS, CDC, NIDDK, and the American Cancer Society.
- **Safety Guardrails (`app/guardrails.py`)**: Strict non-diagnostic system prompt, output sanitizer, and acute urological emergency escalation (e.g., acute urinary retention, heavy blood clots, fever with flank/urinary pain, sudden severe testicular pain).
- **16-Language i18n (`app/i18n.py`)**: Native support for 16 languages including RTL support for Arabic and Urdu.

---

## Quick Start (Local)

1. **Create a virtual environment and install dependencies:**

   ```bash
   cd /Users/anacukic/.gemini/antigravity/scratch/prostate-urinary-chatbot
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment (optional for Demo Mode, required for live Gemini):**

   ```bash
   cp .env.example .env
   # Add your GEMINI_API_KEY in .env (optional: set ENABLE_GOOGLE_SEARCH=true)
   ```

3. **Run the server:**

   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

   Open [http://localhost:8000](http://localhost:8000) in your browser.

4. **Run automated guardrail, rules-engine & API tests:**

   ```bash
   pytest -v
   ```

---

## Run with Docker

```bash
cp .env.example .env
docker compose up --build
```
