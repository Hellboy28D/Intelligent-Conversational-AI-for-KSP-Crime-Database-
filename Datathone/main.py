from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from Datathone.orchestrator import WorkflowRunner

app = FastAPI(
    title="Karnataka State Police - Crime Intelligence Nexus AI Service",
    description="Python Multi-Agent Investigation & PyTorch Graph Intelligence Service",
    version="1.0.0"
)

class InvestigationPayload(BaseModel):
    case_id: str
    query: str

@app.get("/health")
def health_check():
    return {
        "status": "OPERATIONAL",
        "service": "Python FastAPI Multi-Agent AI Engine",
        "framework": "FastAPI"
    }

@app.post("/api/v1/ai/investigate")
def run_investigation(payload: InvestigationPayload):
    try:
        report = WorkflowRunner.run_investigation(payload.case_id, payload.query)
        return report.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🤖 Starting Karnataka Police Python FastAPI AI Service on http://0.0.0.0:8081")
    uvicorn.run(app, host="0.0.0.0", port=8081)
