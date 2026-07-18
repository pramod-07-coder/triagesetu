# TriageSetu

*AI Symptom Triage Assistant · Idea2Impact 2026 · Theme 3: Crisis Management, HealthTech & Emergency Response*

*"Setu" (सेतु) means "bridge" — TriageSetu bridges the gap between a community
health worker's judgment and a doctor's, in places where both are scarce.*

An AI-powered triage tool for community health workers (e.g. ASHA workers) in
rural, low-connectivity areas. It classifies a patient's symptoms into
*Emergency / Urgent / Routine / Self-care*, with plain-language reasoning,
so a health worker can decide fast whether to refer a patient to a hospital.

## Why this design

- *AI is functional at the core* — Claude (via the Anthropic API) reasons
  over the patient's age, symptoms, duration, and vitals to produce a
  clinical triage classification, differential considerations, a confidence
  score, and follow-up questions when key info is missing. This isn't a
  chatbot wrapper — it's a structured decision-support call with a forced
  JSON schema output.
- *Rule-based safety net* — a deterministic red-flag keyword layer runs
  first and independently. The final triage level is always the *more
  severe* of the two, so a network outage or AI hiccup can never silently
  downgrade a real emergency. This also means the tool degrades gracefully
  offline — exactly what's needed in low-connectivity rural settings.
- *Built for low bandwidth* — no frameworks, no build step, plain
  HTML/CSS/JS frontend that loads fast on a basic smartphone connection.

## Project structure

triagesetu/
├── backend/
│   ├── main.py            
│   ├── triage_engine.py   
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── style.css
    └── script.js

## Local setup

### Backend

cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here   # Windows: set ANTHROPIC_API_KEY=your_key_here
python main.py

This starts the API at
http://localhost:8000.visit
http://localhost:8000
in a browser--you should see{"status":"ok",...}.

### Frontend

just open frontend/index.html in a browser.it calls that url default update
API_BASE_URL in script.js once you deploy the backend.

## Getting an Anthropic API key

1.Go to https://console.anthropic.com and sign up
2.Create an API key under Sttings->API Keys
3.New accounts typically get some free trail crredit--plenty for hackthon testing and demo video

## Deployment

Backend — deploy to Render, Railway, or Hugging Face Spaces:
* Render: create a new Web Service, point it at this repo's backend/
  folder, set the start command to uvicorn main:app --host 0.0.0.0 --port $PORT,
  and add ANTHROPIC_API_KEY as an environment variable in the dashboard.
* Railway: similar — new project from repo, set root directory to backend,
  add the environment variable, Railway auto-detects the start command from
  requirements.txt + Procfile (add one if needed: web: uvicorn main:app --host 0.0.0.0 --port $PORT).

Frontend — deploy to Vercel or Netlify:
* Point it at the frontend/ folder as a static site (no build step needed).
* Before deploying, update API_BASE_URL in script.js to your deployed
  backend URL.

Test the deployed link from a different device before submitting — a broken
deployment loses points per the hackathon rules.

## For Submission

* Problem statement: village/rural health workers often triage patients
  under time pressure, with limited clinical training and unreliable
  internet — a wrong call can delay life-saving referral or overload
  hospitals with non-urgent cases.
* Approach: hybrid AI + deterministic rules, so the tool is both smart
  (nuanced reasoning from Claude) and safe (never misses a hard-coded red
  flag, even offline).
* Demo video flow: (1) show a self-care case → green result, (2) show an
  emergency case (e.g. "severe chest pain, can't breathe") → red result with
  red flags listed, (3) briefly show the code where AI + rules combine.


## Next steps to strengthen this further

* Add more red-flag phrases specific to your target region's common
  emergencies (e.g. snake bite protocols, maternal health red flags).
* Add multi-language support (many health workers are more comfortable in a
  regional language than English).
* Add a simple offline queue: if the network is down, store submissions
  locally and sync when connectivity returns.
  
  code