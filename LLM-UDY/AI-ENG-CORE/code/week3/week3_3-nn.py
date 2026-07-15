import boilerplate
from boilerplate import clear
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Meta-Llama-3.1-8B", trust_remote_code=True)
text = "I'm working on learning about tokenizers."
tokens = tokenizer.encode(text) # produces token IDs

character_count = len(text)
word_count = len(text.split(' '))
token_count = len(tokens)

print(f"Character count: {character_count}")
print(f"Word count: {word_count}")
print(f"Token count: {token_count}\n\n")

clear()

decoded_text = tokenizer.decode(tokens)
print(f"Decoded text: {decoded_text}") # watch what the tokens are converted to

clear()

print("""
These are examples of how the tokenizer works. 
Tokenizers are part of the base models, not the LLMs themselves.
The next tier up, (chat/instruct models) are the ones that use the tokenizers.
""")

clear()

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Meta-Llama-3.1-8B-Instruct", trust_remote_code=True)
messages = [
    {"role": "system", "content": "You are a helpful mentor."},
    {"role": "user", "content": "What's the best way to keep learning about LLMs?"},
]
tokens = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
print(tokens)

# This is what is looks like when a model tokenizes code
qwen_tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-32B", trust_remote_code=True)
code = """
def hello_world(person):
    print("Hello", person)
"""
tokens = qwen_tokenizer.encode(code)
for token in tokens:
    print(f"{token}: {qwen_tokenizer.decode([token])}")
