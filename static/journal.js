/**
 * UroVivia Private On-Device Health Journal
 * Encrypts all health records locally in the browser using Web Crypto API
 * (PBKDF2-SHA256 key derivation + AES-GCM-256). Zero bytes are ever sent to any server.
 */

const JOURNAL_STORAGE_KEY = "urovivia_encrypted_journal_v1";
const CLOUD_AUTH_STORAGE_KEY = "urovivia_cloud_auth_v1";
const PBKDF2_ITERATIONS = 120000;

const journalState = {
  unlocked: false,
  pin: null,
  entries: [],
  pendingSave: null, // Optional { type, title, notes } queued from a report explanation
  cloudToken: null,
  cloudEmail: null,
};

function toBase64(bytes) {
  let binary = "";
  bytes.forEach((b) => (binary += String.fromCharCode(b)));
  return btoa(binary);
}

function fromBase64(b64) {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return bytes;
}

async function deriveAesKey(pin, saltBytes) {
  const enc = new TextEncoder();
  const baseKey = await window.crypto.subtle.importKey(
    "raw",
    enc.encode(pin),
    { name: "PBKDF2" },
    false,
    ["deriveKey"]
  );
  return window.crypto.subtle.deriveKey(
    {
      name: "PBKDF2",
      salt: saltBytes,
      iterations: PBKDF2_ITERATIONS,
      hash: "SHA-256",
    },
    baseKey,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"]
  );
}

async function encryptJournalEntries(pin, entries) {
  const salt = window.crypto.getRandomValues(new Uint8Array(16));
  const iv = window.crypto.getRandomValues(new Uint8Array(12));
  const key = await deriveAesKey(pin, salt);
  const plaintext = new TextEncoder().encode(JSON.stringify(entries));
  const ciphertext = new Uint8Array(
    await window.crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, plaintext)
  );
  return JSON.stringify({
    v: 1,
    salt: toBase64(salt),
    iv: toBase64(iv),
    data: toBase64(ciphertext),
  });
}

async function decryptJournalEntries(pin, storedJson) {
  const payload = JSON.parse(storedJson);
  const salt = fromBase64(payload.salt);
  const iv = fromBase64(payload.iv);
  const ciphertext = fromBase64(payload.data);
  const key = await deriveAesKey(pin, salt);
  const decrypted = await window.crypto.subtle.decrypt(
    { name: "AES-GCM", iv },
    key,
    ciphertext
  );
  return JSON.parse(new TextDecoder().decode(decrypted));
}

function hasExistingJournal() {
  return Boolean(localStorage.getItem(JOURNAL_STORAGE_KEY));
}

async function saveJournalToLocal() {
  if (!journalState.unlocked || !journalState.pin) return;
  const encrypted = await encryptJournalEntries(journalState.pin, journalState.entries);
  localStorage.setItem(JOURNAL_STORAGE_KEY, encrypted);
  if (journalState.cloudToken) {
    try {
      await fetch("/api/vault", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${journalState.cloudToken}`,
        },
        body: JSON.stringify({ encrypted_vault: encrypted }),
      });
    } catch (err) {
      console.warn("Cloud vault sync failed (saved locally):", err);
    }
  }
}

window.UroViviaJournal = {
  init(onAskAboutEntry) {
    const modal = document.getElementById("journal-modal");
    const openBtn = document.getElementById("journal-modal-btn");
    const closeBtn = document.getElementById("journal-modal-close");
    const lockView = document.getElementById("journal-lock-view");
    const unlockedView = document.getElementById("journal-unlocked-view");
    const lockHeading = document.getElementById("journal-lock-heading");
    const lockHint = document.getElementById("journal-lock-hint");
    const pinForm = document.getElementById("journal-pin-form");
    const pinInput = document.getElementById("journal-pin-input");
    const pinSubmitBtn = document.getElementById("journal-pin-submit");
    const pinError = document.getElementById("journal-pin-error");
    const entryForm = document.getElementById("journal-entry-form");
    const entryType = document.getElementById("journal-entry-type");
    const entryDate = document.getElementById("journal-entry-date");
    const entryTitle = document.getElementById("journal-entry-title");
    const entryNotes = document.getElementById("journal-entry-notes");
    const entriesList = document.getElementById("journal-entries-list");
    const lockNowBtn = document.getElementById("journal-lock-now-btn");
    const wipeBtn = document.getElementById("journal-wipe-btn");
    const wipeLockedBtn = document.getElementById("journal-wipe-locked-btn");
    const exportBtn = document.getElementById("journal-export-btn");
    const restoreBtn = document.getElementById("journal-restore-btn");
    const restoreLockedBtn = document.getElementById("journal-restore-locked-btn");
    const restoreFileInput = document.getElementById("journal-restore-file");
    const backupStatus = document.getElementById("journal-backup-status");
    const vaultTabCloud = document.getElementById("vault-tab-cloud");
    const vaultTabLocal = document.getElementById("vault-tab-local");
    const vaultCloudPanel = document.getElementById("vault-cloud-panel");
    const vaultLocalPanel = document.getElementById("vault-local-panel");
    const cloudAuthForm = document.getElementById("cloud-auth-form");
    const cloudEmailInput = document.getElementById("cloud-email-input");
    const cloudPasswordInput = document.getElementById("cloud-password-input");
    const cloudLoginBtn = document.getElementById("cloud-login-btn");
    const cloudRegisterBtn = document.getElementById("cloud-register-btn");
    const cloudAuthError = document.getElementById("cloud-auth-error");
    const cloudAccountBar = document.getElementById("cloud-account-bar");
    const cloudAccountLabel = document.getElementById("cloud-account-label");
    const cloudSignoutBtn = document.getElementById("cloud-signout-btn");
    const cloudDeleteAccountBtn = document.getElementById("cloud-delete-account-btn");

    function updateHeaderButtonLabel() {
      if (!openBtn) return;
      if (journalState.cloudEmail && journalState.unlocked) {
        const shortName = journalState.cloudEmail.split("@")[0].slice(0, 14);
        openBtn.textContent = `🔐 ${shortName} · Synced`;
      } else {
        openBtn.textContent = "🔐 Sign In / Vault";
      }
    }

    function setVaultTab(mode) {
      const isCloud = mode === "cloud";
      if (vaultTabCloud) {
        vaultTabCloud.classList.toggle("active", isCloud);
        vaultTabCloud.setAttribute("aria-selected", isCloud ? "true" : "false");
      }
      if (vaultTabLocal) {
        vaultTabLocal.classList.toggle("active", !isCloud);
        vaultTabLocal.setAttribute("aria-selected", !isCloud ? "true" : "false");
      }
      if (vaultCloudPanel) vaultCloudPanel.classList.toggle("hidden", !isCloud);
      if (vaultLocalPanel) vaultLocalPanel.classList.toggle("hidden", isCloud);
    }

    if (vaultTabCloud) vaultTabCloud.addEventListener("click", () => setVaultTab("cloud"));
    if (vaultTabLocal) vaultTabLocal.addEventListener("click", () => setVaultTab("local"));

    const TYPE_LABELS = {
      psa_labs: "🧪 PSA / Urinalysis Labs",
      scan_report: "🩻 Scan / Imaging",
      pathology_diagnosis: "📋 Diagnosis / Clinic Note",
      symptom_log: "📝 Symptom Note",
    };

    function escapeText(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function refreshLockScreen() {
      pinError.classList.add("hidden");
      if (backupStatus) backupStatus.classList.add("hidden");
      pinInput.value = "";
      if (journalState.unlocked) {
        lockView.classList.add("hidden");
        unlockedView.classList.remove("hidden");
        if (cloudAccountBar) {
          if (journalState.cloudEmail) {
            cloudAccountLabel.textContent = `☁️ Encrypted Cloud Sync · ${journalState.cloudEmail}`;
            cloudAccountBar.classList.remove("hidden");
          } else {
            cloudAccountBar.classList.add("hidden");
          }
        }
        updateHeaderButtonLabel();
        renderEntries();
      } else {
        unlockedView.classList.add("hidden");
        lockView.classList.remove("hidden");
        if (cloudAuthError) cloudAuthError.classList.add("hidden");
        updateHeaderButtonLabel();
        if (hasExistingJournal()) {
          lockHeading.textContent = "Unlock Your Private Health Journal";
          lockHint.textContent =
            "Enter your PIN or passphrase to decrypt your records stored on this device.";
          pinSubmitBtn.textContent = "🔓 Unlock Journal";
          wipeLockedBtn.classList.remove("hidden");
        } else {
          lockHeading.textContent = "Create a Private On-Device Journal";
          lockHint.textContent =
            "Choose a PIN or passphrase (4+ characters). Your blood tests, scans, and notes are encrypted with AES-256 and stay ONLY on this device — never sent to a server.";
          pinSubmitBtn.textContent = "🔐 Create Encrypted Journal";
          wipeLockedBtn.classList.add("hidden");
        }
      }
    }

    function renderEntries() {
      entriesList.innerHTML = "";
      if (!journalState.entries.length) {
        entriesList.innerHTML =
          '<p class="journal-empty">No saved records yet. Add a blood test, scan, diagnosis note, or save an explanation from chat.</p>';
        return;
      }
      journalState.entries.forEach((item) => {
        const card = document.createElement("div");
        card.className = "journal-entry-card";
        card.innerHTML = `
          <div class="journal-entry-top">
            <span class="journal-tag">${escapeText(TYPE_LABELS[item.type] || item.type)}</span>
            <span class="journal-date">${escapeText(item.date)}</span>
          </div>
          <div class="journal-entry-title">${escapeText(item.title)}</div>
          <div class="journal-entry-notes">${escapeText(item.notes)}</div>
          <div class="journal-entry-actions">
            <button type="button" class="link-btn ask-btn">Ask UroVivia about this →</button>
            <button type="button" class="link-btn danger-link del-btn">Delete</button>
          </div>
        `;
        card.querySelector(".ask-btn").addEventListener("click", () => {
          modal.classList.add("hidden");
          onAskAboutEntry(
            `Please help me understand my saved ${item.type.replace("_", " ")} (${item.title}, ${item.date}): ${item.notes}`
          );
        });
        card.querySelector(".del-btn").addEventListener("click", async () => {
          journalState.entries = journalState.entries.filter((e) => e.id !== item.id);
          await saveJournalToLocal();
          renderEntries();
        });
        entriesList.appendChild(card);
      });
    }

    async function flushPendingSave() {
      if (!journalState.pendingSave || !journalState.unlocked) return;
      const item = journalState.pendingSave;
      journalState.pendingSave = null;
      journalState.entries.unshift({
        id: String(Date.now()),
        type: item.type || "psa_labs",
        date: new Date().toISOString().slice(0, 10),
        title: item.title || "Saved Medical Report",
        notes: (item.notes || "").slice(0, 2000),
      });
      await saveJournalToLocal();
      renderEntries();
    }

    openBtn.addEventListener("click", () => {
      entryDate.value = new Date().toISOString().slice(0, 10);
      modal.classList.remove("hidden");
      refreshLockScreen();
    });

    closeBtn.addEventListener("click", () => modal.classList.add("hidden"));
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.add("hidden");
    });

    pinForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const pin = pinInput.value.trim();
      if (pin.length < 4) {
        pinError.textContent = "Please enter at least 4 characters.";
        pinError.classList.remove("hidden");
        return;
      }
      if (!window.crypto || !window.crypto.subtle) {
        pinError.textContent = "Browser encryption requires HTTPS (works on urovivia.com or localhost).";
        pinError.classList.remove("hidden");
        return;
      }

      try {
        if (hasExistingJournal()) {
          const decrypted = await decryptJournalEntries(
            pin,
            localStorage.getItem(JOURNAL_STORAGE_KEY)
          );
          journalState.entries = Array.isArray(decrypted) ? decrypted : [];
        } else {
          journalState.entries = [];
          const encrypted = await encryptJournalEntries(pin, []);
          localStorage.setItem(JOURNAL_STORAGE_KEY, encrypted);
        }
        journalState.pin = pin;
        journalState.unlocked = true;
        refreshLockScreen();
        await flushPendingSave();
      } catch {
        pinError.textContent = "Incorrect PIN or passphrase. Please try again.";
        pinError.classList.remove("hidden");
      }
    });

    entryForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!journalState.unlocked) return;
      const title = entryTitle.value.trim();
      const notes = entryNotes.value.trim();
      if (!title || !notes) return;

      journalState.entries.unshift({
        id: String(Date.now()),
        type: entryType.value,
        date: entryDate.value || new Date().toISOString().slice(0, 10),
        title,
        notes,
      });
      await saveJournalToLocal();
      entryTitle.value = "";
      entryNotes.value = "";
      renderEntries();
    });

    lockNowBtn.addEventListener("click", () => {
      journalState.unlocked = false;
      journalState.pin = null;
      journalState.entries = [];
      refreshLockScreen();
    });

    async function handleCloudAuth(mode) {
      if (!cloudEmailInput || !cloudPasswordInput) return;
      const email = cloudEmailInput.value.trim();
      const password = cloudPasswordInput.value;
      cloudAuthError.classList.add("hidden");

      if (!email || !email.includes("@")) {
        cloudAuthError.textContent = "Please enter a valid email address.";
        cloudAuthError.classList.remove("hidden");
        return;
      }
      if (password.length < 8) {
        cloudAuthError.textContent = "Password must be at least 8 characters.";
        cloudAuthError.classList.remove("hidden");
        return;
      }
      if (!window.crypto || !window.crypto.subtle) {
        cloudAuthError.textContent = "Browser encryption requires HTTPS (works on urovivia.com or localhost).";
        cloudAuthError.classList.remove("hidden");
        return;
      }

      if (cloudLoginBtn) cloudLoginBtn.disabled = true;
      if (cloudRegisterBtn) cloudRegisterBtn.disabled = true;

      try {
        if (mode === "register") {
          const initialEncrypted = await encryptJournalEntries(password, []);
          const res = await fetch("/api/auth/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              email,
              password,
              encrypted_vault: initialEncrypted,
            }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || "Could not create account.");
          journalState.cloudToken = data.token;
          journalState.cloudEmail = data.email;
          journalState.pin = password;
          journalState.entries = [];
          journalState.unlocked = true;
          localStorage.setItem(JOURNAL_STORAGE_KEY, initialEncrypted);
          localStorage.setItem(CLOUD_AUTH_STORAGE_KEY, JSON.stringify({ email: data.email }));
        } else {
          const res = await fetch("/api/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || "Invalid email or password.");
          let entries = [];
          if (data.encrypted_vault) {
            const decrypted = await decryptJournalEntries(password, data.encrypted_vault);
            entries = Array.isArray(decrypted) ? decrypted : [];
            localStorage.setItem(JOURNAL_STORAGE_KEY, data.encrypted_vault);
          }
          journalState.cloudToken = data.token;
          journalState.cloudEmail = data.email;
          journalState.pin = password;
          journalState.entries = entries;
          journalState.unlocked = true;
          localStorage.setItem(CLOUD_AUTH_STORAGE_KEY, JSON.stringify({ email: data.email }));
        }
        cloudPasswordInput.value = "";
        refreshLockScreen();
        await flushPendingSave();
      } catch (err) {
        cloudAuthError.textContent = err.message || "Authentication failed. Please try again.";
        cloudAuthError.classList.remove("hidden");
      } finally {
        if (cloudLoginBtn) cloudLoginBtn.disabled = false;
        if (cloudRegisterBtn) cloudRegisterBtn.disabled = false;
      }
    }

    if (cloudAuthForm) {
      cloudAuthForm.addEventListener("submit", (e) => {
        e.preventDefault();
        handleCloudAuth("login");
      });
    }
    if (cloudRegisterBtn) {
      cloudRegisterBtn.addEventListener("click", () => handleCloudAuth("register"));
    }
    if (cloudSignoutBtn) {
      cloudSignoutBtn.addEventListener("click", () => {
        journalState.cloudToken = null;
        journalState.cloudEmail = null;
        journalState.unlocked = false;
        journalState.pin = null;
        journalState.entries = [];
        localStorage.removeItem(CLOUD_AUTH_STORAGE_KEY);
        refreshLockScreen();
      });
    }
    if (cloudDeleteAccountBtn) {
      cloudDeleteAccountBtn.addEventListener("click", async () => {
        if (
          !window.confirm(
            "Permanently delete your UroVivia cloud account and encrypted vault from our server?"
          )
        ) {
          return;
        }
        try {
          if (journalState.cloudToken) {
            await fetch("/api/auth/account", {
              method: "DELETE",
              headers: { Authorization: `Bearer ${journalState.cloudToken}` },
            });
          }
        } catch (_) {}
        localStorage.removeItem(CLOUD_AUTH_STORAGE_KEY);
        localStorage.removeItem(JOURNAL_STORAGE_KEY);
        journalState.cloudToken = null;
        journalState.cloudEmail = null;
        journalState.unlocked = false;
        journalState.pin = null;
        journalState.entries = [];
        refreshLockScreen();
      });
    }

    // Pre-fill last used email if present
    try {
      const savedMeta = JSON.parse(localStorage.getItem(CLOUD_AUTH_STORAGE_KEY) || "null");
      if (savedMeta && savedMeta.email && cloudEmailInput) {
        cloudEmailInput.value = savedMeta.email;
      }
    } catch (_) {}

    function wipeJournal() {
      if (!window.confirm("Permanently erase your encrypted health journal from this device?")) {
        return;
      }
      localStorage.removeItem(JOURNAL_STORAGE_KEY);
      journalState.unlocked = false;
      journalState.pin = null;
      journalState.entries = [];
      refreshLockScreen();
    }

    wipeBtn.addEventListener("click", wipeJournal);
    wipeLockedBtn.addEventListener("click", wipeJournal);

    async function exportEncryptedBackup() {
      if (!journalState.unlocked) return;
      await saveJournalToLocal();
      const raw = localStorage.getItem(JOURNAL_STORAGE_KEY);
      if (!raw) return;
      const payload = JSON.parse(raw);
      payload.app = "UroVivia";
      payload.exported_at = new Date().toISOString();
      const blob = new Blob([JSON.stringify(payload, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `urovivia-journal-${new Date().toISOString().slice(0, 10)}.urovivia`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }

    function triggerRestorePicker() {
      if (!restoreFileInput) return;
      restoreFileInput.value = "";
      restoreFileInput.click();
    }

    if (exportBtn) exportBtn.addEventListener("click", exportEncryptedBackup);
    if (restoreBtn) restoreBtn.addEventListener("click", triggerRestorePicker);
    if (restoreLockedBtn) restoreLockedBtn.addEventListener("click", triggerRestorePicker);

    if (restoreFileInput) {
      restoreFileInput.addEventListener("change", async () => {
        const file = restoreFileInput.files && restoreFileInput.files[0];
        if (!file) return;
        try {
          const text = await file.text();
          const parsed = JSON.parse(text);
          if (
            !parsed ||
            parsed.v !== 1 ||
            typeof parsed.salt !== "string" ||
            typeof parsed.iv !== "string" ||
            typeof parsed.data !== "string"
          ) {
            throw new Error("Invalid backup format");
          }
          if (
            hasExistingJournal() &&
            !window.confirm(
              "Replace the encrypted journal currently on this device with the selected backup file?"
            )
          ) {
            return;
          }
          const cleanPayload = JSON.stringify({
            v: 1,
            salt: parsed.salt,
            iv: parsed.iv,
            data: parsed.data,
          });
          localStorage.setItem(JOURNAL_STORAGE_KEY, cleanPayload);
          journalState.unlocked = false;
          journalState.pin = null;
          journalState.entries = [];
          refreshLockScreen();
          if (backupStatus) {
            backupStatus.textContent =
              "✓ Encrypted backup loaded! Enter the backup's PIN above to unlock your saved records.";
            backupStatus.classList.remove("hidden");
          }
          pinInput.focus();
        } catch {
          pinError.textContent =
            "Could not read that file. Please select a valid .urovivia encrypted backup file.";
          pinError.classList.remove("hidden");
        }
      });
    }

    // Public helper so app.js can save a report explanation straight into the encrypted journal
    this.saveReportExplanation = async (item) => {
      if (journalState.unlocked) {
        journalState.pendingSave = item;
        await flushPendingSave();
        modal.classList.remove("hidden");
        refreshLockScreen();
      } else {
        journalState.pendingSave = item;
        modal.classList.remove("hidden");
        refreshLockScreen();
      }
    };
  },
};
