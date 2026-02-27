import os
from dotenv import load_dotenv

load_dotenv()

print("Environment variables:")
print(f"OLLAMA_API_KEY: {os.getenv('OLLAMA_API_KEY')}")
print(f"OLLAMA_MODEL_NAME: {os.getenv('OLLAMA_MODEL_NAME')}")
print(f"OLLAMA_API_BASE: {os.getenv('OLLAMA_API_BASE')}")
