# Learning Lab

Hi, and thanks for stopping by. This is the repository where I keep my hands-on learning work: the code I write while studying, and the notes I take to make sure I actually understand it.

If you are a recruiter or a hiring manager, this page is written for you. It explains what is here, what each part shows, and where to look first.

## What is in here

| Area | What I am learning | Status |
|------|--------------------|--------|
| [`LLM-UDY/`](LLM-UDY/AI-ENG-CORE/) | LLM engineering: Hugging Face models, running open-weight models locally, using LLMs to port code, and RAG chatbots | Most developed |
| [`PYTHON/`](PYTHON/) | Python fundamentals, plus sample data for ops-style scripting practice | In progress |
| [`GO-UDY/`](GO-UDY/) | Go basics: variables, slices, loops, functions | Early |
| [`ARGOCD/`](ARGOCD/) | A local Argo CD lab on Kubernetes (kind) | Early |

## Where to look first

If you only have a few minutes, these three show the most:

1. **RAG chatbot** in [`LLM-UDY/AI-ENG-CORE/code/week5/`](LLM-UDY/AI-ENG-CORE/code/week5/). It answers questions about a fictional company from a markdown knowledge base. [`ingest.py`](LLM-UDY/AI-ENG-CORE/code/week5/implementation/ingest.py) chunks and embeds the documents into a Chroma vector store, [`answer.py`](LLM-UDY/AI-ENG-CORE/code/week5/implementation/answer.py) retrieves context and calls the model, and [`app.py`](LLM-UDY/AI-ENG-CORE/code/week5/app.py) is a Gradio UI that shows the answer next to the retrieved sources.
2. **Python to C++/Rust porting tool** in [`LLM-UDY/AI-ENG-CORE/code/week4/`](LLM-UDY/AI-ENG-CORE/code/week4/). It sends Python code and a report of the local machine to an LLM, compiles the C++ or Rust it returns, and compares the output and run time against the original. It works with cloud models and with local models through Ollama.
3. **My notes** in [`LLM-UDY/AI-ENG-CORE/NOTES.md`](LLM-UDY/AI-ENG-CORE/NOTES.md). This is my own reference on how LLMs work: tokenization, context windows, quantization, embeddings, RAG, and more. It is the best view of how I think through a new subject.

## How I work

A few habits you will see across the repository:

- **I run things on my own machine.** The LLM course I follow is built around Google Colab. I adapted the exercises to run locally on Apple Silicon (MPS), NVIDIA (CUDA), or CPU, with a locked `uv` environment so the setup is reproducible.
- **I write down what I learn.** Every LLM script has a line-by-line guide in [`code-docs/`](LLM-UDY/AI-ENG-CORE/code-docs/), and the Python chapters each have a notes file. A Cursor rule in the project keeps the guides in step with the code.
- **I make the exercises my own.** The RAG knowledge base is a company I made up (T-REX RIDERS), not the course's sample data, so I had to build and debug the pipeline against content I wrote myself.
- **I keep secrets out of git.** API keys live in a local `.env` file. Only [`.env.example`](LLM-UDY/AI-ENG-CORE/.env.example) is committed.

## Repository layout

```
learning-lab/
├── LLM-UDY/AI-ENG-CORE/   LLM engineering: code, line-by-line docs, notes
│   ├── code/              Runnable scripts, grouped by course week (3 to 5)
│   ├── code-docs/         One guide per script
│   ├── local_helpers/     Device selection (cuda / mps / cpu)
│   ├── scripts/           Environment check
│   └── NOTES.md           My LLM concepts reference
├── PYTHON/
│   ├── CRASHCOURSE/       Fundamentals, one script and one notes file per chapter
│   └── SCRIPTING/         Generated sample logs, CSVs, and configs for scripting practice
├── GO-UDY/                Go exercises and notes
└── ARGOCD/                Local Argo CD lab setup
```

Each area has its own README with more detail and instructions for running the code.

## Credits

The LLM work follows [Ed Donner's LLM Engineering course](https://github.com/ed-donner/llm_engineering). The Python fundamentals follow *Python Crash Course* by Eric Matthes. The course structure and exercise ideas belong to their authors. The local adaptations, the knowledge base, and the notes are mine.
