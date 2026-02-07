import httpx
import asyncio
import os
import json

BASE_URL = "http://localhost:8000"

async def test_auth_and_persistence():
    print("--- Starting Auth and Persistence Verification ---")
    
    async with httpx.AsyncClient() as client:
        # 1. Register
        print("\n1. Testing Registration...")
        register_payload = {
            "username": "testuser_" + os.urandom(2).hex(),
            "password": "testpassword123"
        }
        try:
            resp = await client.post(f"{BASE_URL}/auth/register", json=register_payload, timeout=10.0)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print("Registration Successful!")
                token = resp.json()["access_token"]
            else:
                print(f"Registration Failed: {resp.text}")
                return
        except Exception as e:
            print(f"Registration Error (Is server running?): {e}")
            return

        # 2. Login
        print("\n2. Testing Login...")
        login_payload = {
            "username": register_payload["username"],
            "password": register_payload["password"]
        }
        resp = await client.post(f"{BASE_URL}/auth/login", data=login_payload, timeout=10.0)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            print("Login Successful!")
        else:
            print(f"Login Failed: {resp.text}")
            return

        # 3. Start Interview
        print("\n3. Testing Start Interview...")
        interview_payload = {
            "user_id": register_payload["username"],
            "resume_text": "Experienced Python developer with interest in AI."
        }
        resp = await client.post(f"{BASE_URL}/start_interview", json=interview_payload, timeout=30.0)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            session_id = data["session_id"]
            print(f"Interview Started! Session ID: {session_id}")
            print(f"First Message: {data['message'][:50]}...")
        else:
            print(f"Start Interview Failed: {resp.text}")
            return

        # 4. Chat
        print("\n4. Testing Chat...")
        chat_payload = {
            "session_id": session_id,
            "user_response": "I have 5 years of experience in backend development."
        }
        resp = await client.post(f"{BASE_URL}/chat", json=chat_payload, timeout=60.0)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"Chat Response Received: {data['message'][:50]}...")
            print(f"Phase: {data['phase']}")
            print(f"Is Completed: {data['is_completed']}")
        else:
            print(f"Chat Failed: {resp.text}")
            return

    print("\n--- Verification Complete! ---")

if __name__ == "__main__":
    asyncio.run(test_auth_and_persistence())
