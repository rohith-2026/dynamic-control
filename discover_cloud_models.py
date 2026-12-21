import os
from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv(override=True)

print("\n===== GEMINI MODELS =====")

try:
    key = os.getenv("GEMINI_API_KEY")

    if not key:
        raise RuntimeError("Gemini API key missing")

    client = genai.Client(api_key=key)

    for model in client.models.list():
        if "generateContent" in (model.supported_actions or []):
            print(model.name)

except Exception as e:
    print("Error:", type(e).__name__)
    print("HTTP status:", getattr(e, "code", "Unknown"))

print("\n===== NVIDIA MODELS =====")

try:
    key = os.getenv("NVIDIA_API_KEY")

    if not key:
        raise RuntimeError("NVIDIA API key missing")

    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=key,
        timeout=30
    )

    for model in client.models.list().data:
        print(model.id)

except Exception as e:
    print("Error:", type(e).__name__)
    print("HTTP status:", getattr(e, "status_code", "Unknown"))

print("\n===== COMPLETE =====")
