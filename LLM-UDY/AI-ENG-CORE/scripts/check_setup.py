"""Quick sanity check after `uv sync`. Run with: uv run python scripts/check_setup.py"""

import os
import platform
import sys

from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    print("=== Learn LLM local setup check ===\n")
    print(f"Python:     {sys.version.split()[0]} ({platform.machine()})")
    print(f"Platform:   {platform.platform()}")

    import torch

    print(f"PyTorch:    {torch.__version__}")
    print(f"CUDA:       {torch.cuda.is_available()}")
    print(f"MPS:        {torch.backends.mps.is_available()}")

    from local_helpers.device import get_device

    device = get_device()
    print(f"Best device: {device}")

    # Smoke test tensor ops on the chosen device
    x = torch.ones(2, device=device)
    print(f"Tensor test: {x.sum().item()} (on {device})")

    keys = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
    }
    print("\nAPI keys (set in .env):")
    for name, value in keys.items():
        status = "set" if value else "not set"
        print(f"  {name}: {status}")

    print("\nOllama: install separately if you use local models (https://ollama.com)")
    print("Done.")


if __name__ == "__main__":
    main()
