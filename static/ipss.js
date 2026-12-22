/**
 * UroVivia Interactive IPSS (International Prostate Symptom Score) Quick-Calculator
 * Standard 7 urinary symptom questions (0-5 each, total 0-35) + 1 Quality of Life question (0-6).
 * Educational awareness only — never a medical diagnosis.
 */

const IPSS_QUESTIONS = [
  {
    id: "emptying",
    label: "1. Incomplete Emptying",
    prompt: "Over the past month, how often have you had a sensation of not emptying your bladder completely after you finish urinating?",
  },
  {
    id: "frequency",
    label: "2. Frequency",
    prompt: "Over the past month, how often have you had to urinate again less than two hours after you finished urinating?",
  },
  {
    id: "intermittency",
    label: "3. Intermittency",
    prompt: "Over the past month, how often have you found you stopped and started again several times when you urinated?",
  },
  {
    id: "urgency",
    label: "4. Urgency",
    prompt: "Over the past month, how often have you found it difficult to postpone urination?",
  },
  {
    id: "weak_stream",
    label: "5. Weak Stream",
    prompt: "Over the past month, how often have you had a weak urinary stream?",
  },
  {
    id: "straining",
    label: "6. Straining",
    prompt: "Over the past month, how often have you had to push or strain to begin urination?",
  },
  {
    id: "nocturia",
    label: "7. Nocturia (Nighttime Urination)",
    prompt: "Over the past month, how many times did you most typically get up to urinate from the time you went to bed until the time you got up in the morning?",
    options: ["0 times", "1 time", "2 times", "3 times", "4 times", "5+ times"],
  },
];

const DEFAULT_FREQ_OPTIONS = [
  "0 · Not at all",
  "1 · Less than 1 in 5 times",
  "2 · Less than half the time",
  "3 · About half the time",
  "4 · More than half the time",
  "5 · Almost always",
];

const QOL_OPTIONS = [
  "0 · Delighted",
  "1 · Pleased",
  "2 · Mostly satisfied",
  "3 · Mixed",
  "4 · Mostly dissatisfied",
  "5 · Unhappy",
  "6 · Terrible",
];

window.UroViviaIPSS = {
  init(onDiscussInChat) {
    const modal = document.getElementById("ipss-modal");
    const openBtn = document.getElementById("ipss-modal-btn");
    const sidebarBtn = document.getElementById("ipss-card-btn");
    const closeBtn = document.getElementById("ipss-modal-close");
    const form = document.getElementById("ipss-form");
    const questionsWrap = document.getElementById("ipss-questions-wrap");
    const qolSelect = document.getElementById("ipss-qol-select");
    const scoreValueEl = document.getElementById("ipss-score-value");
    const severityBadgeEl = document.getElementById("ipss-severity-badge");
    const interpretationEl = document.getElementById("ipss-interpretation");
    const discussBtn = document.getElementById("ipss-discuss-btn");
    const saveJournalBtn = document.getElementById("ipss-save-journal-btn");
    const resetBtn = document.getElementById("ipss-reset-btn");

    if (!modal || !questionsWrap || !form) return;

    // Render 7 standard IPSS questions
    questionsWrap.innerHTML = IPSS_QUESTIONS.map((q) => {
      const opts = q.options || DEFAULT_FREQ_OPTIONS;
      const optionsHtml = opts
        .map((label, idx) => `<option value="${idx}">${label}</option>`)
        .join("");
      return `
        <div class="ipss-q-item">
          <div class="ipss-q-text">
            <strong>${q.label}</strong>
            <span>${q.prompt}</span>
          </div>
          <select class="modal-select ipss-select" data-ipss-id="${q.id}" aria-label="${q.label}">
            ${optionsHtml}
          </select>
        </div>
      `;
    }).join("");

    // Render QoL select
    if (qolSelect) {
      qolSelect.innerHTML = QOL_OPTIONS.map(
        (label, idx) => `<option value="${idx}">${label}</option>`
      ).join("");
    }

    function computeResult() {
      const selects = Array.from(questionsWrap.querySelectorAll(".ipss-select"));
      const breakdown = {};
      let total = 0;
      selects.forEach((sel) => {
        const val = parseInt(sel.value, 10) || 0;
        breakdown[sel.dataset.ipssId] = val;
        total += val;
      });
      const qol = qolSelect ? parseInt(qolSelect.value, 10) || 0 : 0;

      let severity = "Mild";
      let badgeClass = "risk-low";
      let note =
        "Mild urinary symptoms (0–7). Routine preventive awareness and discussing any new changes at your regular check-up are helpful.";

      if (total >= 20) {
        severity = "Severe";
        badgeClass = "risk-high";
        note =
          "Severe urinary symptoms (20–35). Scheduling a prompt appointment with a GP or urologist is strongly recommended to evaluate the cause and discuss relief options.";
      } else if (total >= 8) {
        severity = "Moderate";
        badgeClass = "risk-moderate";
        note =
          "Moderate urinary symptoms (8–19). Consider bringing this score to a GP or urologist — benign conditions like enlarged prostate (BPH) are very common and treatable.";
      }

      if (scoreValueEl) scoreValueEl.textContent = `${total} / 35`;
      if (severityBadgeEl) {
        severityBadgeEl.textContent = `${severity} · QoL ${qol}/6`;
        severityBadgeEl.className = `risk-badge ${badgeClass}`;
      }
      if (interpretationEl) interpretationEl.textContent = note;

      return { total, severity, qol, breakdown, note };
    }

    function openModal() {
      computeResult();
      modal.classList.remove("hidden");
    }

    function closeModal() {
      modal.classList.add("hidden");
    }

    questionsWrap.addEventListener("change", computeResult);
    if (qolSelect) qolSelect.addEventListener("change", computeResult);

    if (openBtn) openBtn.addEventListener("click", openModal);
    if (sidebarBtn) sidebarBtn.addEventListener("click", openModal);
    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal();
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        questionsWrap.querySelectorAll(".ipss-select").forEach((s) => (s.value = "0"));
        if (qolSelect) qolSelect.value = "0";
        computeResult();
      });
    }

    if (saveJournalBtn) {
      saveJournalBtn.addEventListener("click", () => {
        const res = computeResult();
        if (window.UroViviaJournal) {
          closeModal();
          window.UroViviaJournal.saveReportExplanation({
            type: "symptom_log",
            title: `IPSS Symptom Score: ${res.total}/35 (${res.severity})`,
            notes: `Total IPSS: ${res.total}/35 (${res.severity}), Quality of Life: ${res.qol}/6 (${QOL_OPTIONS[res.qol]}).\nBreakdown — Emptying: ${res.breakdown.emptying}, Frequency: ${res.breakdown.frequency}, Intermittency: ${res.breakdown.intermittency}, Urgency: ${res.breakdown.urgency}, Weak stream: ${res.breakdown.weak_stream}, Straining: ${res.breakdown.straining}, Nocturia: ${res.breakdown.nocturia}.`,
          });
        }
      });
    }

    if (discussBtn) {
      discussBtn.addEventListener("click", () => {
        const res = computeResult();
        const summaryPrompt =
          `I just completed the IPSS calculator. My IPSS score is ${res.total}/35 (${res.severity}) ` +
          `with a Quality of Life score of ${res.qol}/6 (${QOL_OPTIONS[res.qol]}). ` +
          `Nocturia: ${res.breakdown.nocturia} times/night, Weak stream: ${res.breakdown.weak_stream}/5, ` +
          `Urgency: ${res.breakdown.urgency}/5, Incomplete emptying: ${res.breakdown.emptying}/5. ` +
          `What does this score mean and what should I discuss with my doctor?`;
        closeModal();
        if (typeof onDiscussInChat === "function") {
          onDiscussInChat(summaryPrompt);
        }
      });
    }

    computeResult();
  },
};
