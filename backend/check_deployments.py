"""Quick script to check which Azure OpenAI deployments exist."""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
key = os.environ["AZURE_OPENAI_API_KEY"]

# 1. List deployments via REST
print("=== Listing Azure OpenAI Deployments ===")
try:
    resp = httpx.get(
        f"{endpoint}/openai/deployments?api-version=2024-10-21",
        headers={"api-key": key},
    )
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        for d in data.get("data", []):
            print(f"  Deployment ID: {d['id']}  |  Model: {d.get('model', '?')}")
        if not data.get("data"):
            print("  (No deployments found!)")
    else:
        print(f"  Response: {resp.text[:500]}")
except Exception as e:
    print(f"  Error: {e}")

# 2. Test chat model
print("\n=== Testing Chat Model (gpt-4o) ===")
try:
    from openai import AzureOpenAI
    c = AzureOpenAI(
        api_key=key,
        api_version="2024-02-15-preview",
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    )
    r = c.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": "say hi"}],
        max_tokens=5,
    )
    print(f"  gpt-4o works! Response: {r.choices[0].message.content}")
except Exception as e:
    print(f"  gpt-4o failed: {e}")

# 3. Test embedding model
print("\n=== Testing Embedding Model (text-embedding-3-small) ===")
try:
    r = c.embeddings.create(input="test", model="text-embedding-3-small")
    print(f"  text-embedding-3-small works! Dim: {len(r.data[0].embedding)}")
except Exception as e:
    print(f"  text-embedding-3-small failed: {e}")
