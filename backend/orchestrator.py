from typing import Dict, Any, Optional
import json
import logging
import os
from models import SessionState, Evaluation
from interview_service import InterviewService
from database import get_db

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.sessions: Dict[str, SessionState] = {} # Fallback / In-memory
        self.service = InterviewService()
        
        # Load Prompts
        self.frontend_prompt = self._load_prompt("frontend_system_prompt.md")
        self.behavioral_prompt = self._load_prompt("behavioral_evaluator_prompt.md")
        self.technical_prompt = self._load_prompt("technical_evaluator_prompt.md")

    def _load_prompt(self, filename: str) -> str:
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            prompt_path = os.path.join(base_dir, "prompts", filename)
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Prompt file not found: {filename}")
            return ""

    async def _save_session(self, session: SessionState):
        """Save session to DB if available, else memory."""
        db = await get_db()
        if db is not None:
            await db.sessions.update_one(
                {"session_id": session.session_id},
                {"$set": session.dict()},
                upsert=True
            )
        else:
            self.sessions[session.session_id] = session

    async def _load_session(self, session_id: str) -> Optional[SessionState]:
        """Load session from DB if available, else memory."""
        db = await get_db()
        if db is not None:
            session_data = await db.sessions.find_one({"session_id": session_id})
            if session_data:
                # Remove _id from mongo for pydantic
                session_data.pop("_id", None)
                return SessionState(**session_data)
        
        return self.sessions.get(session_id)

    async def start_session(self, user_id: str, resume_text: str = "") -> Dict[str, Any]:
        session_id = f"session_{user_id}_{os.urandom(4).hex()}"
        new_session = SessionState(
            session_id=session_id,
            user_id=user_id,
            phase=1,
            context={"resume": resume_text}
        )
        await self._save_session(new_session)
        
        # Initial Greeting (Gemini - Frontend)
        greeting = await self.service.generate_interviewer_response(
            self.frontend_prompt,
            "Introduce yourself and ask for a brief introduction.",
            "Phase 1: Screening. Be welcoming."
        )
        
        # Update history and save
        new_session.history.append({"role": "assistant", "content": greeting})
        await self._save_session(new_session)
        
        return {"session_id": session_id, "message": greeting}

    async def process_message(self, session_id: str, user_message: str) -> Dict[str, Any]:
        session = await self._load_session(session_id)
        if not session:
            raise ValueError("Invalid Session ID")
        
        # Update History with user message
        session.history.append({"role": "user", "content": user_message})

        # 1. EVALUATE User Response (Multi-LLM Routing)
        evaluation_result = {}
        
        if session.phase == 1:
            task_prompt = self._get_evaluation_task(session.phase, session.context, user_message)
            evaluation_result = await self.service.evaluate_behavioral(
                self.behavioral_prompt, task_prompt, user_message
            )
        elif session.phase == 2:
            task_prompt = self._get_evaluation_task(session.phase, session.context, user_message)
            evaluation_result = await self.service.evaluate_technical(
                self.technical_prompt, task_prompt, user_message
            )
        elif session.phase == 3:
            task_prompt = self._get_evaluation_task(session.phase, session.context, user_message)
            evaluation_result = await self.service.evaluate_behavioral(
                self.behavioral_prompt, task_prompt, user_message
            )

        # Store evaluation
        session.evaluations.append(Evaluation(**evaluation_result))
        
        # 2. DECIDE Next Step
        next_action, instruction = self._decide_next_step(session, evaluation_result)
        
        if next_action == "end_interview":
            session.is_completed = True
            await self._save_session(session)
            return {"message": "Thank you for your time. The interview is concluded.", "is_completed": True}

        # 3. GENERATE Response (Gemini - Frontend)
        context_str = f"Phase: {session.phase}. Last Eval: {evaluation_result.get('summary', 'N/A')}"
        response_text = await self.service.generate_interviewer_response(
            self.frontend_prompt, instruction, context_str
        )
        
        # Update History with assistant response
        session.history.append({"role": "assistant", "content": response_text})
        
        # Final Save
        await self._save_session(session)

        return {
            "session_id": session_id,
            "message": response_text,
            "phase": session.phase,
            "is_completed": False
        }

    def _get_evaluation_task(self, phase: int, context: Dict, user_message: str) -> str:
        if phase == 1:
            return f"Resume Summary: {context.get('resume', 'N/A')}\nCandidate Answer: {user_message}"
        elif phase == 2:
             return f"Role: {context.get('role', 'SDE')}\nTech Stack: Python/Backend\nCandidate Answer: {user_message}"
        elif phase == 3:
             return f"Context: Scenario Response\nCandidate Answer: {user_message}"
        return ""

    def _decide_next_step(self, session: SessionState, evaluation: Dict) -> tuple[str, str]:
        question_count = len([m for m in session.history if m['role'] == 'assistant'])
        
        score = evaluation.get('technical_accuracy', evaluation.get('clarity', 0))
        
        if 0 < score < 4:
            return "retry", "Ask the candidate to clarify their previous answer with more detail."
        
        if session.phase == 1 and question_count >= 2:
            session.phase = 2
            return "transition", "Move to Phase 2. Ask a technical question about Python decorators."
            
        if session.phase == 2 and question_count >= 4:
             session.phase = 3
             return "transition", "Move to Phase 3. Present a scenario: 'Design a URL shortener'."
             
        if session.phase == 3 and question_count >= 6:
            return "end_interview", "Wrap up the interview."

        return "next_question", "Ask a relevant follow-up question."
