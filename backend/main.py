from fastapi.staticfiles import StaticFiles
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from triage_engine import run_triage

app = FastAPI(title="TriageSetu", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/app", StaticFiles(directory="../frontend", html=True), name="frontend")

class TriageRequest(BaseModel):
    age: int = Field(..., ge=0, le=120)
    sex: str
    symptoms_text: str = Field(..., min_length=3)
    duration: str | None = None
    vitals: str | None = None

class DifferentialConsideration(BaseModel):
    condition: str
    likelihood: str

class TriageResponse(BaseModel):
    triage_level: str
    confidence_source: str
    confidence: str
    red_flags_detected: list[str]
    key_symptoms_identified: list[str]
    differential_considerations: list[DifferentialConsideration]
    follow_up_questions: list[str]
    reasoning: str
    recommended_action: str

@app.get("/")
def health_check():
    return {"status": "ok", "service": "TriageSetu"}

@app.post("/triage", response_model=TriageResponse)
def triage(request: TriageRequest):
    try:
        return run_triage(
            age=request.age,
            sex=request.sex,
            symptoms_text=request.symptoms_text,
            duration=request.duration,
            vitals=request.vitals,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Triage failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)