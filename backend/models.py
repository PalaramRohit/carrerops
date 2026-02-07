from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union

# === Input Models (API Requests) ===
class StartInterviewRequest(BaseModel):
    user_id: str
    resume_text: Optional[str] = None
    role: Optional[str] = "Software Engineer"

class ChatRequest(BaseModel):
    session_id: str
    user_response: str

# === Internal Models (State) ===

class Evaluation(BaseModel):
    """Generic evaluation structure for backend output"""
    clarity: Optional[int] = None
    structure: Optional[int] = None
    content_depth: Optional[int] = None
    confidence: Optional[int] = None
    technical_accuracy: Optional[int] = None
    depth_of_understanding: Optional[int] = None
    explanation_quality: Optional[int] = None
    problem_understanding: Optional[int] = None
    decision_quality: Optional[int] = None
    communication_clarity: Optional[int] = None
    star: Optional[Dict[str, int]] = None
    summary: Optional[str] = None
    remarks: Optional[str] = None

class SessionState(BaseModel):
    session_id: str
    user_id: str
    phase: int = 1  # 1, 2, or 3
    history: List[Dict[str, str]] = []  # [{"role": "user", "content": "..."}, ...]
    evaluations: List[Evaluation] = []
    current_question: Optional[str] = None
    context: Dict[str, Any] = {} # Store resume, role, etc.
    is_completed: bool = False

# === Output Models (API Responses) ===
class InterviewResponse(BaseModel):
    session_id: str
    message: str # The frontend persona's response
    phase: int
    is_completed: bool = False
