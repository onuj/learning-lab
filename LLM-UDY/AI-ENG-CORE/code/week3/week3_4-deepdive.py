import boilerplate
from boilerplate import clear
from transformers import AutoTokenizer, AutoModelForCausalLM, TextStreamer, BitsAndBytesConfig
import gc
import torch

clear()

LLAMA = "meta-llama/Meta-Llama-3.1-8B-Instruct"
PHI = "microsoft/phi-4-mini-instruct"
GEMMA = "google/gemma-3-8b-it"
QWEN = "Qwen/Qwen3-4B-Instruct-2507"
DEEPSEEK = "deepseek-ai/DeepSeek-R1-Distill-Qwen-8B"

messages = [
    {"role": "user", "content": "Quote me a famouse quote from Final Fantasy VII game"}
]

# Quantization config allows us to load the model into memory and use less memory
quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)

tokenizer = AutoTokenizer.from_pretrained(LLAMA)
tokenizer.pad_token = tokenizer.eos_token
inputs = tokenizer.apply_chat_template(messages, return_tensors="pt").to("mps")

model = AutoModelForCausalLM.from_pretrained(LLAMA, quantization_config=quant_config, device_map="auto")
memory = model.get_memory_footprint() / 1e6

print("\n\n==========================")
print(f"Memory footprint: {memory:,.1f} MB")
print("==========================")

clear()

print(model)
