import os
import sys
import time

# Ensure backend is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def clean_text(text):
    return text.replace("\n", " ").strip()

def run_test():
    print("Initializing Orchestrator with Multi-LLM Setup...")
    try:
        orch = Orchestrator()
    except Exception as e:
        print(f"FAILED to initialize: {e}")
        return

    user_id = "test_user_rohit"
    resume = "Python Developer with 3 years of experience in Django and FastAPI."
    
    print(f"\n--- [START] Session for {user_id} ---")
    start_resp = orch.start_session(user_id, resume)
    session_id = start_resp["session_id"]
    print(f"🤖 AI (Gemini): {clean_text(start_resp['message'])}")
    
    # --- Turn 1: Introduction (Phase 1 - Behavioral) ---
    user_msg = "Hi, I'm Rohit. I've been working as a backend developer for 3 years, mostly building APIs."
    print(f"\n👤 User: {user_msg}")
    
    print("... Processing (Sending to Behavioral Evaluator [Cerebras/gpt-oss]) ...")
    resp = orch.process_message(session_id, user_msg)
    
    # Check evaluation results
    last_eval = orch.sessions[session_id].evaluations[-1]
    print(f"📊 Eval Score (Clarity): {last_eval.clarity}/10")
    print(f"🤖 AI (Gemini): {clean_text(resp['message'])}")
    
    # --- Turn 2: Behavioral Follow-up (Phase 1) ---
    user_msg = "I led a team of 4 to migrate a monolith to microservices using Docker."
    print(f"\n👤 User: {user_msg}")
    
    print("... Processing (Sending to Behavioral Evaluator [Cerebras/gpt-oss]) ...")
    resp = orch.process_message(session_id, user_msg)
    
    last_eval = orch.sessions[session_id].evaluations[-1]
    print(f"📊 Eval Score (Clarity): {last_eval.clarity}/10")
    print(f"🤖 AI (Gemini): {clean_text(resp['message'])}")

    # Check Phase Transition
    current_phase = orch.sessions[session_id].phase
    print(f"\n[Transition Check] Current Phase: {current_phase}")
    
    # --- Turn 3: Technical Question (Phase 2 - Technical) ---
    # Only if we transitioned, otherwise force it for testing
    if current_phase == 1:
        print("Force transitioning to Phase 2 for testing...")
        orch.sessions[session_id].phase = 2
    
    user_msg = "For handling race conditions, I use database row locking or Redis distributed locks."
    print(f"\n👤 User: {user_msg}")
    
    print("... Processing (Sending to Technical Evaluator [Cerebras/Llama 3.3]) ...")
    resp = orch.process_message(session_id, user_msg)
    
    last_eval = orch.sessions[session_id].evaluations[-1]
    print(f"📊 Eval Score (Accuracy): {last_eval.technical_accuracy}/10")
    print(f"🤖 AI (Gemini): {clean_text(resp['message'])}")

    print("\n--- TEST COMPLETE ---")

if __name__ == "__main__":
    run_test()
