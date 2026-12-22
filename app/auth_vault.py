"""Zero-knowledge encrypted cloud vault & email/password authentication.

Privacy-first architecture:
- Passwords are hashed with per-user random salt + PBKDF2-HMAC-SHA256 (200,000 iterations).
- Journal records remain encrypted client-side in the browser (AES-GCM-256) before sync,
  so the server stores ONLY opaque ciphertext blobs — never plaintext health records.
- Uses PostgreSQL automatically when DATABASE_URL is set (Supabase / Render Postgres),
  and falls back cleanly to local SQLite otherwise.
"""

from datetime import datetime, timedelta, timezone
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
from typing import Optional, Tuple


PBKDF2_ITERATIONS = 200_000
TOKEN_TTL_DAYS = 14


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(encoded: str) -> bytes:
    pad = "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode(encoded + pad)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${_b64url_encode(salt)}${_b64url_encode(dk)}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, iter_str, salt_b64, dk_b64 = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        salt = _b64url_decode(salt_b64)
        expected = _b64url_decode(dk_b64)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def create_auth_token(user_id: str, email: str, secret_key: str) -> str:
    exp = int((datetime.now(timezone.utc) + timedelta(days=TOKEN_TTL_DAYS)).timestamp())
    payload = _b64url_encode(
        json.dumps({"uid": user_id, "email": email, "exp": exp}, separators=(",", ":")).encode("utf-8")
    )
    sig = _b64url_encode(
        hmac.new(secret_key.encode("utf-8"), payload.encode("ascii"), hashlib.sha256).digest()
    )
    return f"{payload}.{sig}"


def verify_auth_token(token: str, secret_key: str) -> Optional[Tuple[str, str]]:
    try:
        payload_b64, sig_b64 = token.split(".", 1)
        expected_sig = _b64url_encode(
            hmac.new(secret_key.encode("utf-8"), payload_b64.encode("ascii"), hashlib.sha256).digest()
        )
        if not hmac.compare_digest(sig_b64, expected_sig):
            return None
        data = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if int(data.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
            return None
        return str(data["uid"]), str(data["email"])
    except Exception:
        return None


class AuthVaultStore:
    """Stores user accounts and opaque AES-256 encrypted vault blobs (Postgres or SQLite)."""

    def __init__(self, database_url: str = "", sqlite_path: str = "urovivia_vault.db", secret_key: str = "") -> None:
        self.database_url = database_url.strip()
        self.sqlite_path = sqlite_path
        self.secret_key = secret_key.strip() or os.environ.get("AUTH_SECRET_KEY") or secrets.token_hex(32)
        self._use_postgres = self.database_url.startswith(("postgres://", "postgresql://"))
        self._init_schema()

    def _connect_sqlite(self) -> sqlite3.Connection:
        Path(self.sqlite_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _connect_postgres(self):
        import psycopg  # type: ignore

        url = self.database_url
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return psycopg.connect(url)

    def _init_schema(self) -> None:
        ddl = """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            encrypted_vault TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        """
        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute(ddl)
                conn.commit()
        else:
            with self._connect_sqlite() as conn:
                conn.execute(ddl)
                conn.commit()

    @property
    def backend_name(self) -> str:
        return "postgres" if self._use_postgres else "sqlite"

    def register_user(self, email: str, password: str, encrypted_vault: Optional[str] = None) -> Tuple[str, str]:
        clean_email = email.strip().lower()
        user_id = secrets.token_hex(16)
        pw_hash = hash_password(password)
        now = datetime.now(timezone.utc).isoformat()

        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id FROM users WHERE email = %s", (clean_email,))
                    if cur.fetchone():
                        raise ValueError("An account with this email already exists.")
                    cur.execute(
                        "INSERT INTO users (id, email, password_hash, encrypted_vault, created_at, updated_at) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (user_id, clean_email, pw_hash, encrypted_vault, now, now),
                    )
                conn.commit()
        else:
            with self._connect_sqlite() as conn:
                existing = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
                if existing:
                    raise ValueError("An account with this email already exists.")
                conn.execute(
                    "INSERT INTO users (id, email, password_hash, encrypted_vault, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (user_id, clean_email, pw_hash, encrypted_vault, now, now),
                )
                conn.commit()

        token = create_auth_token(user_id, clean_email, self.secret_key)
        return user_id, token

    def login_user(self, email: str, password: str) -> Tuple[str, str, Optional[str], Optional[str]]:
        clean_email = email.strip().lower()
        row = None
        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT id, email, password_hash, encrypted_vault, updated_at FROM users WHERE email = %s",
                        (clean_email,),
                    )
                    res = cur.fetchone()
                    if res:
                        row = {
                            "id": res[0],
                            "email": res[1],
                            "password_hash": res[2],
                            "encrypted_vault": res[3],
                            "updated_at": res[4],
                        }
        else:
            with self._connect_sqlite() as conn:
                res = conn.execute(
                    "SELECT id, email, password_hash, encrypted_vault, updated_at FROM users WHERE email = ?",
                    (clean_email,),
                ).fetchone()
                if res:
                    row = dict(res)

        if not row or not verify_password(password, row["password_hash"]):
            raise ValueError("Invalid email or password.")

        token = create_auth_token(row["id"], row["email"], self.secret_key)
        return row["id"], token, row["encrypted_vault"], row["updated_at"]

    def get_vault(self, user_id: str) -> Tuple[Optional[str], Optional[str]]:
        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT encrypted_vault, updated_at FROM users WHERE id = %s", (user_id,))
                    res = cur.fetchone()
                    if not res:
                        raise KeyError("Account not found.")
                    return res[0], res[1]
        with self._connect_sqlite() as conn:
            res = conn.execute("SELECT encrypted_vault, updated_at FROM users WHERE id = ?", (user_id,)).fetchone()
            if not res:
                raise KeyError("Account not found.")
            return res["encrypted_vault"], res["updated_at"]

    def save_vault(self, user_id: str, encrypted_vault: str) -> str:
        now = datetime.now(timezone.utc).isoformat()
        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE users SET encrypted_vault = %s, updated_at = %s WHERE id = %s",
                        (encrypted_vault, now, user_id),
                    )
                    if cur.rowcount == 0:
                        raise KeyError("Account not found.")
                conn.commit()
        else:
            with self._connect_sqlite() as conn:
                cur = conn.execute(
                    "UPDATE users SET encrypted_vault = ?, updated_at = ? WHERE id = ?",
                    (encrypted_vault, now, user_id),
                )
                if cur.rowcount == 0:
                    raise KeyError("Account not found.")
                conn.commit()
        return now

    def delete_account(self, user_id: str) -> bool:
        if self._use_postgres:
            with self._connect_postgres() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
                    deleted = cur.rowcount > 0
                conn.commit()
                return deleted
        with self._connect_sqlite() as conn:
            cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return cur.rowcount > 0
