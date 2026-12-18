import os
import time
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import login

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

hf_token = os.getenv("HF_TOKEN")
hf_logged_in = False

if hf_token and hf_token.startswith("hf_"):
    print("HF_TOKEN is set")
    login(token=hf_token, add_to_git_credential=True)
    hf_logged_in = True
else:
    print("HF_TOKEN is not set — add HF_TOKEN=hf_... to .env")


def clear():
    time.sleep(5)
    os.system("cls" if os.name == "nt" else "clear")
