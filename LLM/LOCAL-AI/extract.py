import json
import os
import sys

import requests

# The server address comes from the environment, so it is not in this public repo.
URL = os.environ["LLAMA_URL"] + "/v1/chat/completions"
KEY = os.environ["LLAMA_API_KEY"]

email = "Hi parents! The winter concert is next Tuesday at 6:30pm in the gym."

body = {
    "model": "qwen3.6",
    "messages": [
        {
            "role": "system",
            "content": 'Extract the event. Reply with JSON only: {"event": string, "date": "YYYY-MM-DD"}. Today is 2026-12-17.',
        },
        {"role": "user", "content": email},
    ],
    "temperature": 0,
    "max_tokens": 500,
    "response_format": {"type": "json_object"},
    "chat_template_kwargs": {"enable_thinking": False},
}

try:
    response = requests.post(
        URL, headers={"Authorization": f"Bearer {KEY}"}, json=body, timeout=10
    )
    response.raise_for_status()
except requests.exceptions.HTTPError:
    sys.exit(f"The server refused the request: {response.status_code}")
except requests.exceptions.RequestException as error:
    sys.exit(f"Could not reach the server: {type(error).__name__}")

reply = response.json()["choices"][0]["message"]["content"]
try:
    data = json.loads(reply)
except json.JSONDecodeError:
    sys.exit(f"The model did not return JSON: {reply[:80]}")

print("Event:", data["event"])
print("Date:", data["date"])
