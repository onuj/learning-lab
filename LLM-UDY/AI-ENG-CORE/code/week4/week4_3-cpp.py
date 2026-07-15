import os
import subprocess
import time

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from system_info import retrieve_system_info

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)
openai_api_key = os.getenv("OPENAI_API_KEY")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
google_api_key = os.getenv("GOOGLE_API_KEY")

openai = OpenAI()
anthropic_url = "https://api.anthropic.com/v1"
gemini_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
anthropic = OpenAI(api_key=anthropic_api_key, base_url=anthropic_url)
gemini = OpenAI(api_key=google_api_key, base_url=gemini_url)

OPENAI_MODEL = "gpt-5"
CLAUDE_MODEL = "claude-sonnet-4-6"
GEMINI_MODEL = "gemini-3-pro"

system_info = retrieve_system_info()

def clear():
    time.sleep(5)
    os.system("cls" if os.name == "nt" else "clear")

# message = f"""
# Here is a report of the system information for my machine.
# I want to run a C++ compiler to compile a single C++ file called main.cpp and then execute it in the simplest way possible.
# Please reply with whether I nned to install any C++ compiler to do this. If so, please provide the simplest step by step instructions to do so.

# If I'm already setup to compile C++ code, then I'd like to run something like this in Python to compile and execute the code:
# ```python
# compile_command = # something here
# compile_result = subprocess.run(compile_command, check=True, capture_output=True, text=True)
# run_command = # something here
# run_result = subprocess.run(run_command, check=True, capture_output=True, text=True)
# return run_result.stdout
# ```
# Please tell me exactly what I should use for the compile_command and run_command.

# System information:
# {system_info}
# """

# print("Processing...")

# reponse = openai.chat.completions.create(model=OPENAI_MODEL, messages=[{"role": "user", "content": message}])

# clear()
# print(reponse.choices[0].message.content)

# Commands retrieve from chat completion response that's commented out above
compile_command = ["clang++", "main.cpp", "-o", "main"]
run_command = ["./main"]

system_prompt = """
Your task is to convert Python code into high performance C++ code.
Respond only with the C++ code. Do not provide any explanations.
The C++ response needs to produce an identical output in the fastest possible time.
"""


def user_prompt(python_code):
    return f"""
Port this Python code to C++ with the fastest possible implementation that produces identical output in the least time.
The system information is:
{system_info}
Your response will be written to a file called main.cpp and then compiled and executed.
The compile command is:
{compile_command}
Respond only with C++ code.
Python code to port:
```python
{python_code}
```
"""


def messages(python_code):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt(python_code)}
    ]


def write_output(cpp):
    with open("main.cpp", "w", encoding="utf-8") as f:
        f.write(cpp)


def port(client, model, python):
    effort = "high" if 'gpt' in model else None
    response = client.chat.completions.create(model=model, messages=messages(python), reasoning_effort=effort)
    reply = response.choices[0].message.content
    reply = reply.replace("```cpp", "").replace("```", "")
    write_output(reply)


py = """
print("I'm too tired for actual coding. It's 1:20AM!!!")
"""


def run_python(code):
    globals = {"__builtins__": __builtins__}
    exec(code, globals)

print("Python output:")
run_python(py)

print("\n\nC++ output (Using OpenAI):")
port(openai, OPENAI_MODEL, py)


def compile_and_run():
    subprocess.run(compile_command, check=True, capture_output=True, text=True)
    print(subprocess.run(run_command, check=True, capture_output=True, text=True).stdout)

    return


compile_and_run()
