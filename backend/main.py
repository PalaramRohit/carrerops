from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from orchestrator import Orchestrator
from models import StartInterviewRequest, ChatRequest, InterviewResponse

from auth import router as auth_router
from database import db

# Load environment variables
load_dotenv()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Interview System Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(auth_router)

# Database lifecycle
@app.on_event("startup")
async def startup_db_client():
    await db.connect_db()

@app.on_event("shutdown")
async def shutdown_db_client():
    await db.close_db()

# Initialize Orchestrator
orchestrator = Orchestrator()

# Simple health check
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Interview Backend is running"}

@app.post("/start_interview")
async def start_interview(request: StartInterviewRequest):
    try:
        # Pass db object if orchestrator is updated to use it
        result = await orchestrator.start_session(request.user_id, request.resume_text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=InterviewResponse)
async def chat(request: ChatRequest):
    try:
        result = await orchestrator.process_message(request.session_id, request.user_response)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
