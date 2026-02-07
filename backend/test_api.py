import requests
import time
import sys

BASE_URL = "http://127.0.0.1:8000"

def test_backend_api():
    print("Waiting for server to start...")
    # Simple retry loop to wait for server
    for i in range(10):
        try:
            requests.get(f"{BASE_URL}/health")
            print("Server is UP!")
            break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
            print(f"Waiting... {i+1}")
    else:
        print("Server failed to start.")
        sys.exit(1)

    # 1. Start Interview
    print("\n[TEST] /start_interview")
    payload = {
        "user_id": "api_test_user",
        "resume_text": "Experienced Python Developer with Flask and AWS skills."
    }
    resp = requests.post(f"{BASE_URL}/start_interview", json=payload)
    if resp.status_code == 200:
        data = resp.json()
        session_id = data["session_id"]
        print(f"✅ Success. Session ID: {session_id}")
        print(f"🤖 AI: {data['message']}")
    else:
        print(f"❌ Failed: {resp.text}")
        sys.exit(1)

    # 2. Chat (Behavioral)
    print("\n[TEST] /chat (Behavioral)")
    chat_payload = {
        "session_id": session_id,
        "user_response": "Hi, I have 5 years of experience in building scalable web apps."
    }
    resp = requests.post(f"{BASE_URL}/chat", json=chat_payload)
    if resp.status_code == 200:
        data = resp.json()
        print(f"✅ Success. Phase: {data['phase']}")
        print(f"🤖 AI: {data['message']}")
    else:
        print(f"❌ Failed: {resp.text}")
        sys.exit(1)

    print("\n✅ API Integration Test Passed!")

if __name__ == "__main__":
    test_backend_api()
