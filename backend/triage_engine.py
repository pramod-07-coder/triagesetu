"""
Core triage logic for TriageSetu.

1. Red-flag rules (offline, instant, deterministic safety net)
2. Groq (Llama 3.3 70B) reasoning (differential considerations, confidence, follow-up questions)
Final level = the more severe of the two, so AI can never downgrade a real emergency.
"""

import os
import json
from groq import Groq

RED_FLAGS = {
    "chest pain": "Possible cardiac emergency",
    "difficulty breathing": "Respiratory distress",
    "can't breathe": "Respiratory distress",
    "shortness of breath": "Respiratory distress",
    "unconscious": "Loss of consciousness",
    "not responding": "Loss of consciousness",
    "seizure": "Neurological emergency",
    "convulsion": "Neurological emergency",
    "heavy bleeding": "Uncontrolled hemorrhage",
    "severe bleeding": "Uncontrolled hemorrhage",
    "blue lips": "Hypoxia (low oxygen)",
    "blue face": "Hypoxia (low oxygen)",
    "severe abdominal pain": "Possible surgical emergency",
    "signs of stroke": "Stroke",
    "face drooping": "Stroke",
    "slurred speech": "Stroke",
    "high fever in infant": "Pediatric emergency",
    "snake bite": "Envenomation emergency",
    "poisoning": "Poisoning/toxic ingestion",
    "suicidal": "Mental health emergency",
    "severe dehydration": "Severe dehydration",
}

TRIAGE_ORDER = ["Self-care", "Routine", "Urgent", "Emergency"]


def _severity_rank(level: str) -> int:
    return TRIAGE_ORDER.index(level) if level in TRIAGE_ORDER else 0


def check_red_flags(symptoms_text: str) -> list[str]:
    text = symptoms_text.lower()
    return [desc for phrase, desc in RED_FLAGS.items() if phrase in text]


SYSTEM_PROMPT = """You are a clinical triage assistant supporting community health \
workers (such as ASHA workers) in low-resource, low-connectivity rural settings. \
You do NOT replace a doctor. Think like an experienced triage nurse: consider \
multiple possible conditions before settling on an urgency level, and be honest \
about uncertainty rather than guessing confidently.

Urgency levels:
- Emergency: immediate life threat, needs ambulance/hospital NOW.
- Urgent: needs medical attention within hours, same day.
- Routine: should see a clinic/doctor within a few days.
- Self-care: can be managed at home with advice, monitor for worsening.

If critical information is missing that would change your classification, list \
1-2 short, specific follow-up questions instead of guessing. Still give your best \
current classification based on what's known, but lower your confidence accordingly.

Always err toward caution when uncertain. Respond ONLY with a valid JSON object, no \
markdown formatting, no code fences, no extra text, in exactly this shape:
{
  "key_symptoms_identified": ["symptom1", "symptom2"],
  "differential_considerations": [{"condition": "name", "likelihood": "high|medium|low"}],
  "confidence": "high|medium|low",
  "follow_up_questions": ["question1"],
  "triage_level": "Emergency|Urgent|Routine|Self-care",
  "reasoning": "2-3 short sentences in plain language",
  "recommended_action": "1-2 short sentences on what to do next"
}"""


def call_groq(age, sex, symptoms_text, duration, vitals) -> dict:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set.")

    client = Groq(api_key=api_key)

    user_prompt = f"""Patient details:
- Age: {age}
- Sex: {sex}
- Symptoms: {symptoms_text}
- Duration: {duration or "not specified"}
- Known vitals: {vitals or "not available"}

Assess this patient and respond with the required JSON object only."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )

    text = response.choices[0].message.content.strip()
    return json.loads(text)


def run_triage(age: int, sex: str, symptoms_text: str, duration: str | None, vitals: str | None) -> dict:
    red_flags = check_red_flags(symptoms_text)
    rule_based_level = "Emergency" if red_flags else "Routine"

    try:
        ai_result = call_groq(age, sex, symptoms_text, duration, vitals)
        ai_level = ai_result.get("triage_level", "Routine")
        reasoning = ai_result.get("reasoning", "")
        recommended_action = ai_result.get("recommended_action", "")
        key_symptoms = ai_result.get("key_symptoms_identified", [])
        differentials = ai_result.get("differential_considerations", [])
        confidence = ai_result.get("confidence", "medium")
        follow_up_questions = ai_result.get("follow_up_questions", [])
        source = "AI (Llama 3.3 70B via Groq) + rule-based safety net"

        if red_flags and ai_level != "Emergency":
            confidence = "low"

    except Exception as e:
        ai_level = rule_based_level
        reasoning = (
            "AI reasoning unavailable right now, so this result is based on the "
            "rule-based red-flag safety net only. " + (f"({str(e)})" if str(e) else "")
        )
        recommended_action = "Seek in-person medical evaluation as soon as possible."
        key_symptoms, differentials, follow_up_questions = [], [], []
        confidence = "low"
        source = "Rule-based safety net only (AI unavailable)"

    final_level = max([rule_based_level, ai_level], key=_severity_rank)

    return {
        "triage_level": final_level,
        "confidence_source": source,
        "confidence": confidence,
        "red_flags_detected": red_flags,
        "key_symptoms_identified": key_symptoms,
        "differential_considerations": differentials,
        "follow_up_questions": follow_up_questions,
        "reasoning": reasoning,
        "recommended_action": recommended_action,
    }