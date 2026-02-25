import os
import time
from dotenv import load_dotenv
import anthropic

env_path = os.path.join(os.path.dirname(__file__), "..", "..", "myphonicsbooks", ".env")
load_dotenv(env_path)

key = os.environ.get("ANTHROPIC_API_KEY")
print(f"Key loaded: {bool(key)} (starts with: {key[:10] if key else 'None'})")

try:
    print("Testing Anthropic connection...")
    start = time.time()
    client = anthropic.Anthropic(api_key=key, timeout=5.0)
    
    response = client.messages.create(
        model="claude-3-7-sonnet-20250219",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say 'hello world' and nothing else."}]
    )
    print(f"Success! Response in {time.time() - start:.2f}s: {response.content[0].text}")
except Exception as e:
    print(f"Error! Failed in {time.time() - start:.2f}s: {str(e)}")
