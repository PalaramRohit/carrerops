import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def test_prompt_loading():
    try:
        orch = Orchestrator()
        print(f"Frontend Prompt Loaded: {len(orch.frontend_prompt)} chars")
        print(f"Behavioral Prompt Loaded: {len(orch.behavioral_prompt)} chars")
        print(f"Technical Prompt Loaded: {len(orch.technical_prompt)} chars")
        
        if len(orch.frontend_prompt) > 0 and len(orch.behavioral_prompt) > 0 and len(orch.technical_prompt) > 0:
            print("SUCCESS: All prompts loaded.")
            return True
        else:
            print("FAILURE: Prompts missing.")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    test_prompt_loading()
