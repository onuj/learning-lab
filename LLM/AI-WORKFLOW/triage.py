import json
import os
import sys

import requests

url = os.environ["WEBUI_URL"] + "/api/chat/completions"
key = os.environ["WEBUI_KEY"]

PROMPT = """You are a Linux support engineer. Read the log below.
Reply with JSON only, using exactly these three keys:
"service": the name of the failing service
"severity": one of "low", "medium", "high"
"summary": one sentence saying what failed

Log:
"""


def ask(model, question):
    reply = requests.post(
        url,
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": model,
            "stream": False,
            "temperature": 0,
            "messages": [{"role": "user", "content": question}],
        },
        timeout=60,
    )
    reply.raise_for_status()
    return reply.json()["choices"][0]["message"]["content"]


with open(sys.argv[1]) as file:
    log = file.read()

answer = ask("qwen-small-gpu", PROMPT + log)
text = answer.strip().removeprefix("```json").removesuffix("```")
ticket = json.loads(text)
if ticket["severity"] not in ["low", "medium", "high"]:
    sys.exit("Unknown severity")
print(ticket)

reply = input("Create this ticket? Type yes: ")
if reply != "yes":
    sys.exit("Stopped. Nothing was created.")

response = requests.post(
    os.environ["GITLAB_URL"] + "/api/v4/projects/lab%2Flearning-lab/issues",
    headers={"PRIVATE-TOKEN": os.environ["GITLAB_TOKEN"]},
    json={
        "title": ticket["summary"],
        "description": "Service: "
        + ticket["service"]
        + "\n\nSeverity: "
        + ticket["severity"],
    },
    timeout=30,
)
response.raise_for_status()
print("Created:", response.json()["web_url"])
