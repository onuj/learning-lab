"""Pick the best PyTorch device on your machine (CUDA, MPS, or CPU)."""

import torch


def get_device() -> str:
    """Return a device string suitable for `.to(device)` and model loading."""
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def get_torch_device() -> torch.device:
    return torch.device(get_device())
