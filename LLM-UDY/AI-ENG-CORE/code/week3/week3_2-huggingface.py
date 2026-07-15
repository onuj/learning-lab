import boilerplate
from boilerplate import clear
import platform
import subprocess

import torch
import soundfile as sf

from transformers import pipeline
from diffusers import DiffusionPipeline, AutoPipelineForText2Image
from datasets import load_dataset

# Check GPU availability and type (CUDA or MPS)
if torch.cuda.is_available():
    result = subprocess.run(["nvidia-smi"], capture_output=True, text=True)
    gpu_info = result.stdout + result.stderr
    if gpu_info.find("failed") >= 0 or result.returncode != 0:
        print("Not connected to a GPU")
    else:
        print(gpu_info)
elif torch.backends.mps.is_available():
    chip = subprocess.run(
        ["sysctl", "-n", "machdep.cpu.brand_string"],
        capture_output=True,
        text=True,
    ).stdout.strip()
    gpu_info = f"Connected to Apple GPU (Metal / MPS)\nChip: {chip}\nPlatform: {platform.platform()}"
    print(gpu_info)
else:
    print("Not connected to a GPU")

clear()

# Check sentiment analysis
sentiment_analyzer = pipeline("sentiment-analysis", device="mps")
results = sentiment_analyzer("I'm super excited to learn about LLMs!")
print(results)

clear()

# Check sentiment analysis with optimized model
sentiment_analyzer_optimized = pipeline("sentiment-analysis", device="mps", model="nlptown/bert-base-multilingual-uncased-sentiment")
result = sentiment_analyzer_optimized("I'm super excited to learn about LLMs!")
print(result)

clear()

ner = pipeline("ner", device="mps")
result = ner("I'm learning about pipelines with Hugging Face!")
for entity in result:
    print(entity)

clear()

summarizer = pipeline("summarization", device="mps")
text = """
The Hugging Face transformers library is an incredibly versatile and powerful tool for NLP.
It allows users to perform a wide range of tasks such as text classification, named entity recognition, and question answering, etc.
It's an extremely popular library that's widely used by the open-source data science community.
It lowers the barrier to entry into the field by providing Data Scientists with a productive way to work with transformer models.
"""
summary = summarizer(text, max_length=50, min_length=20, do_sample=False)
print(summary[0]['summary_text'])

clear()

translator = pipeline(
    "translation",
    model="facebook/nllb-200-distilled-600M",
    src_lang="eng_Latn",
    tgt_lang="kor_Hang",
    device="mps",
)

result = translator("I'm learning about pipelines with Hugging Face!")
print(result)
print("-" * 100)
print(result[0]['translation_text'])

pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", torch_dtype=torch.float16, use_safetensors=True, variant="fp16")
pipe.to(device="mps")
prompt = "A solo Korean male student learning AI Engineering in a vibrant pop-art style"
image = pipe(prompt=prompt, num_inference_steps=5, guidance_scale=0.5).images[0]

output_path = "generated_image.png"
image.save(output_path)
print(f"Image saved to {output_path}")

synthesizer = pipeline("text-to-speech", "microsoft/speecht5_tts", device="mps")
embedding_dataset = load_dataset("Matthijs/cmu-arctic-xvectors", split="validation", trust_remote_code=True)
speaker_embeddings = torch.tensor(embedding_dataset[7306]["xvector"]).unsqueeze(0)
speech = synthesizer("Hello, are you still studying to be LLM Engineer?", forward_params={"speaker_embeddings": speaker_embeddings})

output_path = "generated_speech.wav"
sf.write(output_path, speech["audio"], speech["sampling_rate"])
print(f"Speech saved to {output_path}")
