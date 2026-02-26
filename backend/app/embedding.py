"""
Embedding module — Azure OpenAI integration.
Strictly aligned with architecture.md, prompt.rules.md.

Phase 2: Embedding calls only (no LLM generation here).
"""

import os

from openai import AzureOpenAI


def get_embedding_client() -> AzureOpenAI:
    """
    Initialize Azure OpenAI client for embeddings.

    Supports a separate embedding resource via:
      AZURE_OPENAI_EMBEDDING_API_KEY / AZURE_OPENAI_EMBEDDING_ENDPOINT
    Falls back to the shared AZURE_OPENAI_API_KEY / AZURE_OPENAI_ENDPOINT.
    """
    # Prefer dedicated embedding credentials, fall back to shared ones
    api_key = os.environ.get("AZURE_OPENAI_EMBEDDING_API_KEY") or os.environ.get("AZURE_OPENAI_API_KEY")
    endpoint = os.environ.get("AZURE_OPENAI_EMBEDDING_ENDPOINT") or os.environ.get("AZURE_OPENAI_ENDPOINT")

    if not api_key or not endpoint:
        raise RuntimeError(
            "Missing Azure OpenAI embedding credentials. "
            "Set AZURE_OPENAI_EMBEDDING_API_KEY + AZURE_OPENAI_EMBEDDING_ENDPOINT "
            "(or AZURE_OPENAI_API_KEY + AZURE_OPENAI_ENDPOINT) in your .env."
        )

    return AzureOpenAI(api_key=api_key, api_version="2023-05-15", azure_endpoint=endpoint)


def embed_text(text: str) -> list[float]:
    """
    Generate embedding vector for given text using Azure OpenAI.

    Args:
        text: Text to embed (question or chunk content).

    Returns:
        Embedding vector (list[float], dimension 1536).

    Raises:
        RuntimeError: If Azure OpenAI call fails.
    """
    client = get_embedding_client()
    embedding_deployment = os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

    if not embedding_deployment:
        raise RuntimeError(
            "Missing AZURE_OPENAI_EMBEDDING_DEPLOYMENT environment variable. "
            "Set it to your Azure OpenAI embedding model deployment name."
        )

    try:
        response = client.embeddings.create(
            input=text,
            model=embedding_deployment,
        )
        return response.data[0].embedding
    except Exception as e:
        raise RuntimeError(f"Azure OpenAI embedding call failed: {e}")
