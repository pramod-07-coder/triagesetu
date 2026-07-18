const API_BASE_URL = "";

const form = document.getElementById("triage-form");
const resultBox = document.getElementById("result");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");
const submitBtn = document.getElementById("submit-btn");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  resultBox.classList.add("hidden");
  errorEl.classList.add("hidden");
  loadingEl.classList.remove("hidden");
  submitBtn.disabled = true;

  const payload = {
    age: Number(document.getElementById("age").value),
    sex: document.getElementById("sex").value,
    symptoms_text: document.getElementById("symptoms").value,
    duration: document.getElementById("duration").value || null,
    vitals: document.getElementById("vitals").value || null,
  };

  try {
    const response = await fetch(API_BASE_URL + "/triage", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.detail || ("Server error (" + response.status + ")"));
    }

    const data = await response.json();
    renderResult(data);
  } catch (err) {
    errorEl.textContent = "Could not get triage result: " + err.message;
    errorEl.classList.remove("hidden");
  } finally {
    loadingEl.classList.add("hidden");
    submitBtn.disabled = false;
  }
});

function renderResult(data) {
  const badge = document.getElementById("level-badge");
  badge.textContent = data.triage_level;
  badge.className = "level-badge level-" + data.triage_level;

  const confidenceTag = document.getElementById("confidence-tag");
  confidenceTag.textContent = "Confidence: " + data.confidence;
  confidenceTag.className = "confidence-tag confidence-" + data.confidence;

  const redFlagsEl = document.getElementById("red-flags");
  if (data.red_flags_detected && data.red_flags_detected.length > 0) {
    redFlagsEl.textContent = "Rule-based red flags detected: " + data.red_flags_detected.join(", ");
    redFlagsEl.classList.remove("hidden");
  } else {
    redFlagsEl.classList.add("hidden");
  }

  const followUpBox = document.getElementById("follow-up-box");
  const followUpList = document.getElementById("follow-up-list");
  followUpList.innerHTML = "";
  if (data.follow_up_questions && data.follow_up_questions.length > 0) {
    data.follow_up_questions.forEach(function (q) {
      const li = document.createElement("li");
      li.textContent = q;
      followUpList.appendChild(li);
    });
    followUpBox.classList.remove("hidden");
  } else {
    followUpBox.classList.add("hidden");
  }

  document.getElementById("key-symptoms").textContent =
    (data.key_symptoms_identified || []).join(", ") || "-";

  const differentialsEl = document.getElementById("differentials");
  differentialsEl.innerHTML = "";
  (data.differential_considerations || []).forEach(function (d) {
    const li = document.createElement("li");
    li.textContent = d.condition + " (" + d.likelihood + " likelihood)";
    differentialsEl.appendChild(li);
  });

  document.getElementById("reasoning").textContent = data.reasoning;
  document.getElementById("action").textContent = data.recommended_action;
  document.getElementById("source").textContent = "Source: " + data.confidence_source;

  resultBox.classList.remove("hidden");
}