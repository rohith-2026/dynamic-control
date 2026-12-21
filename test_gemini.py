import os
from dotenv import load_dotenv
from google import genai
from litellm import completion

load_dotenv(override=True)

key = os.environ["GEMINI_API_KEY"]
client = genai.Client(api_key=key)

models = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash"
]

for model in models:
    print(f"\n===== {model} =====")

    try:
        response = client.models.generate_content(
            model=model,
            contents="Reply with only OK."
        )
        print("Google SDK:", response.text)

    except Exception as e:
        print("Google SDK FAILED:", type(e).__name__)
        print("Status:", getattr(e, "code", "Unknown"))

    try:
        response = completion(
            model=f"gemini/{model}",
            api_key=key,
            messages=[
                {"role": "user", "content": "Reply with only OK."}
            ],
            max_tokens=128,
            timeout=30,
            num_retries=0
        )
        print("LiteLLM:", response.choices[0].message.content)

    except Exception as e:
        print("LiteLLM FAILED:", type(e).__name__)
        print("Status:", getattr(e, "status_code", "Unknown"))

print("\n===== COMPLETE =====")
