import requests
import json

url = "https://api.cerebras.ai/v1/chat/completions"
# Using the FIRST key provided by user
api_key = "csk-ky9y2m46cht9j65988ty3d6de93h8c4tvecnttyy3m9rf5cw" 
model = "llama-3.1-8b" # Trying standard ID for 8B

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
print(f"Model: {model}")
try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
