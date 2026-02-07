import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_interview_flow():
    print("🔹 Testing /health...")
    try:
        r = requests.get(f"{BASE_URL}/health")
        print(r.json())
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running. Please start it with 'uvicorn main:app --reload'")
        return

    print("\n🔹 Testing /start_interview...")
    payload = {
        "user_id": "test_user_1",
        "resume_text": "Experienced Python Developer with 5 years in backend design."
    }
    r = requests.post(f"{BASE_URL}/start_interview", json=payload)
    if r.status_code != 200:
        print(f"❌ Failed: {r.text}")
        return
    
    data = r.json()
    session_id = data["session_id"]
    print(f"✅ Session Started: {session_id}")
    print(f"🤖 Agent: {data['message']}")

    # Simulate Conversation
    conversation = [
        "I am a backend developer passionate about scalable systems.",
        "I usually use Python with FastAPI and PostgreSQL.",
        "To handle race conditions, I use database-level locking or Redis for distributed locks."
    ]

    for answer in conversation:
        print(f"\n👤 User: {answer}")
        chat_payload = {
            "session_id": session_id,
            "user_response": answer
        }
        r = requests.post(f"{BASE_URL}/chat", json=chat_payload)
        
        if r.status_code != 200:
            print(f"❌ Chat Failed: {r.text}")
            break
            
        resp = r.json()
        print(f"🤖 Agent (Phase {resp['phase']}): {resp['message']}")
        
        if resp.get("is_completed"):
            print("\n✅ Interview Completed!")
            break
        
        time.sleep(1)

if __name__ == "__main__":
    test_interview_flow()
