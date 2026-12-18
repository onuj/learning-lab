import json
import os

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

response = requests.post(
    URL, headers={"Authorization": f"Bearer {KEY}"}, json=body, timeout=60
)
print("Status:", response.status_code)
response.raise_for_status()

reply = response.json()["choices"][0]["message"]["content"]
data = json.loads(reply)
print("Event:", data["event"])
print("Date:", data["date"])
