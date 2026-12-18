# Learning Lab

Hi, and thanks for stopping by. This is where I keep my hands-on learning work: the code I write while studying, and the notes I take to make sure I understand it.

If you are a recruiter or a hiring manager, this page is written for you. It explains what is here, what each part shows, and where to look first.

## What is in here

| Area | What I am learning | Status |
|------|--------------------|--------|
| [`OPENTOFU/`](OPENTOFU/) | Infrastructure as code: creating virtual machines on Proxmox from files | Active |
| [`ANSIBLE/`](ANSIBLE/) | Configuration management: setting up what runs on those machines | Active |
| [`.gitlab-ci.yml`](.gitlab-ci.yml) | CI/CD: a pipeline on my own GitLab server that checks every push | Active |
| [`LLM/LOCAL-AI/`](LLM/LOCAL-AI/) | Calling a self-hosted model through its API: tokens, temperature, system messages, structured output | Active |
| [`LLM/`](LLM/AI-ENG-CORE/) | LLM engineering: Hugging Face models, running open-weight models locally, using LLMs to port code, and RAG chatbots | Most developed |
| [`PYTHON/`](PYTHON/) | Python fundamentals, plus sample data for ops-style scripting practice | In progress |

## Where to look first

If you only have a few minutes, these show the most.

### Infrastructure and automation

These three work together in my home lab. Two commands rebuild a working server from nothing: `tofu apply` creates the machine, and `ansible-playbook` sets up everything on it.

1. **Virtual machines from code** in [`OPENTOFU/`](OPENTOFU/). [`web01.tf`](OPENTOFU/web01.tf) and [`gitlab.tf`](OPENTOFU/gitlab.tf) each describe a Rocky Linux VM, cloned from a cloud-init template on Proxmox. Addresses and names are variables, so nothing about my network is in the code. The [OpenTofu README](OPENTOFU/README.md) covers the template and the limited-rights API account that OpenTofu uses.
2. **Server setup with Ansible** in [`ANSIBLE/`](ANSIBLE/). [`setup.yml`](ANSIBLE/setup.yml) installs Docker, reboots only when the system needs it, runs Keycloak in a container, and installs a GitLab runner. [`gitlab.yml`](ANSIBLE/gitlab.yml) installs GitLab itself. Both are safe to run again: a second run changes nothing.
3. **A CI pipeline** in [`.gitlab-ci.yml`](.gitlab-ci.yml). Every push is checked on a self-hosted GitLab server, by a runner that starts a fresh container for each job. One job checks the OpenTofu formatting and structure. The other scans the full git history for secrets with Gitleaks.

### LLM engineering

1. **RAG chatbot** in [`LLM/AI-ENG-CORE/code/week5/`](LLM/AI-ENG-CORE/code/week5/). It answers questions about a fictional company from a markdown knowledge base. [`ingest.py`](LLM/AI-ENG-CORE/code/week5/implementation/ingest.py) chunks and embeds the documents into a Chroma vector store, [`answer.py`](LLM/AI-ENG-CORE/code/week5/implementation/answer.py) retrieves context and calls the model, and [`app.py`](LLM/AI-ENG-CORE/code/week5/app.py) is a Gradio UI that shows the answer next to the retrieved sources.
2. **Python to C++/Rust porting tool** in [`LLM/AI-ENG-CORE/code/week4/`](LLM/AI-ENG-CORE/code/week4/). It sends Python code and a report of the local machine to an LLM, compiles the C++ or Rust it returns, and compares the output and run time against the original. It works with cloud models and with local models through Ollama.
3. **My notes** in [`LLM/AI-ENG-CORE/NOTES.md`](LLM/AI-ENG-CORE/NOTES.md). This is my own reference on how LLMs work: tokenization, context windows, quantization, embeddings, RAG, and more. It is the best view of how I think through a new subject.

## How I work

A few habits you will see across the repository:

- **I build it, then I break it.** For the infrastructure work, I changed a VM by hand to see how OpenTofu reports drift, rebooted a server to find out which services come back, and pushed broken code to watch the pipeline stop it.
- **I keep secrets and private details out of git.** API keys live in local `.env` files, and only [`.env.example`](LLM/AI-ENG-CORE/.env.example) is committed. OpenTofu's real values and state stay on my machine, with a [`terraform.tfvars.example`](OPENTOFU/terraform.tfvars.example) to show what is needed. Passwords that Ansible uses are in an encrypted Ansible Vault file that is not in this repository.
- **I run things on my own machines.** The servers are Proxmox VMs at home. The LLM course I follow is built around Google Colab, and I adapted the exercises to run locally on Apple Silicon (MPS), NVIDIA (CUDA), or CPU, with a locked `uv` environment so the setup is reproducible.
- **I write down what I learn.** Every LLM script has a line-by-line guide in [`code-docs/`](LLM/AI-ENG-CORE/code-docs/), and the Python chapters each have a notes file. A Cursor rule in the project keeps the guides in step with the code.
- **I make the exercises my own.** The RAG knowledge base is a company I made up (T-REX RIDERS), not the course's sample data, so I had to build and debug the pipeline against content I wrote myself.

## Repository layout

```
learning-lab/
├── OPENTOFU/              Proxmox VMs as code: provider, variables, one file per VM
├── ANSIBLE/               Playbooks: web server with Keycloak and a runner, and GitLab
├── .gitlab-ci.yml         Pipeline: OpenTofu checks and a secret scan
├── LLM/LOCAL-AI/          Notes and a script for calling my own model server
├── LLM/AI-ENG-CORE/   LLM engineering: code, line-by-line docs, notes
│   ├── code/              Runnable scripts, grouped by course week (3 to 5)
│   ├── code-docs/         One guide per script
│   ├── local_helpers/     Device selection (cuda / mps / cpu)
│   ├── scripts/           Environment check
│   └── NOTES.md           My LLM concepts reference
└── PYTHON/
    ├── CRASHCOURSE/       Fundamentals, one script and one notes file per chapter
    └── SCRIPTING/         Generated sample logs, CSVs, and configs for scripting practice
```

The pipeline file is here so you can read it, but it runs on my own GitLab server, not on GitHub.

## Credits

The LLM work follows [Ed Donner's LLM Engineering course](https://github.com/ed-donner/llm_engineering). The Python fundamentals follow *Python Crash Course* by Eric Matthes. The course structure and exercise ideas belong to their authors. The local adaptations, the knowledge base, and the notes are mine.
