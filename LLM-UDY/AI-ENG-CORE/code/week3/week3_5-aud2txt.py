import boilerplate
from pathlib import Path
import requests
import torch

from boilerplate import clear
from openai import OpenAI
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig, TextStreamer, AutoModelForSpeechSeq2Seq, pipeline

LLAMA = "meta-llama/Llama-3.1-8B-Instruct"
audio_filename = str(Path(__file__).resolve().parent / "sample.mp3")
audio_file = open(audio_filename, "rb")

pipe = pipeline(
    "automatic-speech-recognition",
    model="openai/whisper-medium.en",
    device="mps",
    dtype=torch.float16,
    return_timestamps=True
)

result = pipe(audio_filename)
transcription = result["text"]

clear()

print("\n\n==========================")
print("Hugging Face Transcription")
print(transcription)
print("==========================")

# OpenAI Transcription was worse than the Hugging Face Transcription
# AUDIO_MODEL = "gpt-4o-mini-transcribe"
# openai_api_key = os.getenv("OPENAI_API_KEY")
# client = OpenAI(api_key=openai_api_key)
# transcription = client.audio.transcriptions.create(
#     model=AUDIO_MODEL,
#     file=audio_file,
#     response_format="text"
# )

# print("\n\n==========================")
# print("OpenAI Transcription")
# print(transcription)
# print("==========================")

