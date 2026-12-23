"""Integration tests for UroVivia FastAPI endpoints, guided intake flow, and privacy erasure."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint():
    client = TestClient(create_app())
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["storage"] == "in-memory-only"


def test_full_guided_intake_flow_and_privacy_delete():
    client = TestClient(create_app())

    start = client.post("/api/sessions", json={"guided_mode": True})
    assert start.status_code == 200
    data = start.json()
    sid = data["session_id"]
    assert data["intake_step"] == "age"
    assert len(data["quick_replies"]) > 0

    steps = [
        ("I am 58", "family_history"),
        ("My father had prostate cancer", "screening_history"),
        ("I have never had a PSA blood test", "lifestyle"),
        ("I currently smoke", "symptoms"),
        ("I noticed blood in my urine", "completed"),
    ]
    last_body = None
    for msg, expected_step in steps:
        res = client.post("/api/chat", json={"session_id": sid, "message": msg})
        assert res.status_code == 200
        last_body = res.json()
        assert last_body["intake_step"] == expected_step

    assert last_body is not None
    assert last_body["risk_assessment"]["tier"] == "high"
    assert last_body["risk_assessment"]["recommend_doctor_visit"] is True
    assert len(last_body["recommended_articles"]) >= 2

    followup = client.post(
        "/api/chat",
        json={"session_id": sid, "message": "What questions should I ask my urologist?"},
    )
    assert followup.status_code == 200
    assert len(followup.json()["reply"]) > 20

    erase = client.delete(f"/api/sessions/{sid}")
    assert erase.status_code == 200
    assert erase.json()["deleted"] is True

    after_erase = client.post("/api/chat", json={"session_id": sid, "message": "Hello?"})
    assert after_erase.status_code == 404


def test_emergency_escalation_interrupts_flow():
    client = TestClient(create_app())
    sid = client.post("/api/sessions", json={"guided_mode": False}).json()["session_id"]

    res = client.post(
        "/api/chat",
        json={"session_id": sid, "message": "I cannot urinate at all and my bladder feels like it will burst"},
    )
    assert res.status_code == 200
    assert "immediate medical attention" in res.json()["reply"].lower()


def test_articles_endpoint():
    client = TestClient(create_app())
    res = client.get("/api/knowledge/articles", params={"topic": "bph"})
    assert res.status_code == 200
    articles = res.json()
    assert len(articles) >= 1
    assert any("prostate" in a["title"].lower() or "bph" in a["title"].lower() for a in articles)


def test_languages_endpoint_and_rtl():
    client = TestClient(create_app())
    res = client.get("/api/languages")
    assert res.status_code == 200
    body = res.json()
    codes = {lang["code"] for lang in body["languages"]}
    assert {"en", "es", "fr", "pt", "it", "de", "sr", "ar", "ja", "hi", "el", "tr", "ur", "id", "ru", "sw"}.issubset(codes)

    ar = client.post("/api/sessions", json={"guided_mode": True, "language": "ar"}).json()
    assert ar["language"] == "ar"
    assert ar["rtl"] is True
    assert "UroVivia" in ar["reply"]

    ur = client.post("/api/sessions", json={"guided_mode": True, "language": "ur"}).json()
    assert ur["language"] == "ur"
    assert ur["rtl"] is True


def test_multilingual_spanish_guided_flow_detects_high_risk():
    client = TestClient(create_app())
    start = client.post("/api/sessions", json={"guided_mode": True, "language": "es"}).json()
    sid = start["session_id"]
    assert start["language"] == "es"
    assert "bienvenido" in start["reply"].lower()

    steps = [
        "Tengo 61 años",
        "Mi padre tuvo cáncer de próstata",
        "Nunca me he hecho una prueba de PSA",
        "No fumo, hago ejercicio regularmente",
        "Noté sangre en la orina",
    ]
    last = None
    for msg in steps:
        res = client.post("/api/chat", json={"session_id": sid, "message": msg, "language": "es"})
        assert res.status_code == 200
        last = res.json()

    assert last is not None
    assert last["intake_step"] == "completed"
    assert last["risk_assessment"]["tier"] == "high"
    assert "Consulta Médica Pronta" in last["risk_assessment"]["headline"]


def test_doctor_visit_prep_endpoint_and_translation():
    client = TestClient(create_app())
    start = client.post("/api/sessions", json={"guided_mode": False, "language": "es"}).json()
    sid = start["session_id"]

    client.post(
        "/api/chat",
        json={"session_id": sid, "message": "Noté sangre en la orina", "language": "es"},
    )

    prep = client.post(f"/api/sessions/{sid}/visit-prep", json={"target_language": "en"})
    assert prep.status_code == 200
    body = prep.json()
    assert body["language"] == "en"
    assert body["risk_tier"] == "high"
    assert len(body["questions_for_doctor"]) >= 3
    assert len(body["screening_notes"]) >= 1

    missing = client.post("/api/sessions/nonexistent/visit-prep", json={})
    assert missing.status_code == 404


def test_screening_calendar_ics_export():
    client = TestClient(create_app())
    sid = client.post("/api/sessions", json={"guided_mode": True, "language": "en"}).json()["session_id"]
    client.post("/api/chat", json={"session_id": sid, "message": "I am 56"})

    res = client.get(f"/api/sessions/{sid}/screening-calendar.ics")
    assert res.status_code == 200
    assert "text/calendar" in res.headers["content-type"]
    assert "BEGIN:VCALENDAR" in res.text
    assert "BEGIN:VEVENT" in res.text
    assert "PSA" in res.text
    assert "END:VCALENDAR" in res.text

    missing = client.get("/api/sessions/nonexistent/screening-calendar.ics")
    assert missing.status_code == 404


def test_analyze_report_endpoint_validation_and_demo_explanation():
    client = TestClient(create_app())
    sid = client.post("/api/sessions", json={"guided_mode": False, "language": "en"}).json()["session_id"]

    res = client.post(
        f"/api/sessions/{sid}/analyze-report",
        data={"report_type": "psa_labs", "notes": "Explain Free/Total PSA ratio"},
        files={"file": ("psa_results.pdf", b"%PDF-1.4 fake pdf bytes", "application/pdf")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["report_type"] == "psa_labs"
    assert body["filename"] == "psa_results.pdf"
    assert "psa" in body["explanation"].lower()

    bad = client.post(
        f"/api/sessions/{sid}/analyze-report",
        data={"report_type": "other"},
        files={"file": ("script.txt", b"hello", "text/plain")},
    )
    assert bad.status_code == 400

    missing = client.post(
        "/api/sessions/nonexistent/analyze-report",
        data={"report_type": "psa_labs"},
        files={"file": ("labs.pdf", b"%PDF-1.4", "application/pdf")},
    )
    assert missing.status_code == 404


def test_clinic_floating_widget_script_served():
    client = TestClient(create_app())
    res = client.get("/static/widget.js")
    assert res.status_code == 200
    assert "uv-launcher" in res.text
    assert "data-clinic" in res.text


def test_ipss_calculator_script_served():
    client = TestClient(create_app())
    res = client.get("/static/ipss.js")
    assert res.status_code == 200
    assert "UroViviaIPSS" in res.text


def test_hospital_directory_endpoint():
    client = TestClient(create_app())

    all_res = client.get("/api/hospitals/directory")
    assert all_res.status_code == 200
    all_items = all_res.json()
    assert len(all_items) >= 5

    uk_res = client.get("/api/hospitals/directory", params={"region": "uk"})
    assert uk_res.status_code == 200
    uk_items = uk_res.json()
    uk_names = " ".join(item["name"].lower() for item in uk_items)
    assert "royal marsden" in uk_names
    assert "uclh" in uk_names
    assert "christie" in uk_names
    assert "addenbrooke" in uk_names
    assert any("nhs" in item["organization"].lower() for item in uk_items)
    assert all(item["region"] in ("uk", "global") for item in uk_items)

    us_res = client.get("/api/hospitals/directory", params={"region": "us"})
    assert us_res.status_code == 200
    us_names = " ".join(item["name"].lower() for item in us_res.json())
    assert "memorial sloan kettering" in us_names
    assert "mayo clinic" in us_names
    assert "johns hopkins" in us_names

    eu_res = client.get("/api/hospitals/directory", params={"region": "eu"})
    assert eu_res.status_code == 200
    eu_names = " ".join(item["name"].lower() for item in eu_res.json())
    assert "martini-klinik" in eu_names
    assert "gustave roussy" in eu_names
    assert "karolinska" in eu_names
    assert "resavska 51" in eu_names


def test_journal_encrypted_backup_restore_served():
    client = TestClient(create_app())
    res = client.get("/static/journal.js")
    assert res.status_code == 200
    assert "exportEncryptedBackup" in res.text
    assert "urovivia-journal-" in res.text


def test_cloud_auth_and_encrypted_vault_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setenv("VAULT_SQLITE_PATH", str(tmp_path / "test_vault.db"))
    monkeypatch.setenv("AUTH_SECRET_KEY", "test-secret-key-123456")
    from app.config import get_settings

    get_settings.cache_clear()
    client = TestClient(create_app())

    # 1. Register new account with an opaque encrypted vault blob
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "patient@example.com",
            "password": "StrongPassword123!",
            "encrypted_vault": '{"v":1,"salt":"abc","iv":"def","data":"ciphertext1"}',
        },
    )
    assert reg.status_code == 200
    reg_body = reg.json()
    assert reg_body["email"] == "patient@example.com"
    assert reg_body["vault_backend"] == "sqlite"
    token = reg_body["token"]

    # 2. Duplicate registration rejected with 409
    dup = client.post(
        "/api/auth/register",
        json={"email": "patient@example.com", "password": "StrongPassword123!"},
    )
    assert dup.status_code == 409

    # 3. Wrong password rejected with 401
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "patient@example.com", "password": "WrongPassword!"},
    )
    assert bad_login.status_code == 401

    # 4. Valid login returns token and encrypted vault
    login = client.post(
        "/api/auth/login",
        json={"email": "patient@example.com", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    assert "ciphertext1" in login.json()["encrypted_vault"]

    # 5. Update & fetch encrypted vault via Bearer token
    headers = {"Authorization": f"Bearer {token}"}
    put_res = client.put(
        "/api/vault",
        headers=headers,
        json={"encrypted_vault": '{"v":1,"salt":"abc","iv":"def","data":"ciphertext2"}'},
    )
    assert put_res.status_code == 200

    get_res = client.get("/api/vault", headers=headers)
    assert get_res.status_code == 200
    assert "ciphertext2" in get_res.json()["encrypted_vault"]

    # 6. Unauthenticated vault access returns 401
    assert client.get("/api/vault").status_code == 401

    # 7. GDPR account deletion erases user + vault
    del_res = client.delete("/api/auth/account", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True

    # 8. Login fails after deletion
    after_del = client.post(
        "/api/auth/login",
        json={"email": "patient@example.com", "password": "StrongPassword123!"},
    )
    assert after_del.status_code == 401
    get_settings.cache_clear()


def test_tts_endpoint_returns_503_in_demo_mode():
    client = TestClient(create_app())
    res = client.post("/api/tts", json={"text": "Hello from UroVivia", "language": "en"})
    assert res.status_code == 503
