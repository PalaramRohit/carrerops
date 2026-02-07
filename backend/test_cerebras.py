import requests
import os
import json

url = "https://api.cerebras.ai/v1/chat/completions"
api_key = "csk-43cjv6rfwe9wph8xt5vjxm44t526ry8y3yet2m38nkmhmkkf" # Hardcoded for test
model = "llama-3.3-70b"

payload = {
    "model": model,
    "messages": [{"role": "user", "content": "Hello"}],
    "temperature": 0.7
}

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

print(f"Testing URL: {url}")
try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
