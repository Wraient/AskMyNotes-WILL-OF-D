"""
LLM generation module — Azure OpenAI chat completion.
Strictly aligned with prompt.rules.md, architecture.md.

Phase 2: Answer generation with context injection and refusal enforcement.
"""

import os

from openai import AzureOpenAI

from app.constants import REFUSAL_TEMPLATE, SYSTEM_PROMPT


def get_llm_client() -> AzureOpenAI:
    """
    Initialize Azure OpenAI client for chat completion.
    Reads AZURE_OPENAI_* environment variables.
    """
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")

    if not api_key or not endpoint:
        raise RuntimeError(
            "Missing AZURE_OPENAI_API_KEY or AZURE_OPENAI_ENDPOINT environment variables."
        )

    return AzureOpenAI(api_key=api_key, api_version="2024-02-15-preview", azure_endpoint=endpoint)


def generate_answer(
    question: str,
    context_chunks: str,
    subject_name: str,
) -> str:
    """
    Generate answer using Azure OpenAI with strict context-only constraint.

    System prompt enforces:
    - Answer ONLY from provided context.
    - No external knowledge.
    - Exact refusal format if insufficient context.

    Args:
        question: User's question.
        context_chunks: Retrieved context (concatenated chunk content).
        subject_name: Name of the subject for refusal message.

    Returns:
        Generated answer (or exact refusal format).

    Raises:
        RuntimeError: If Azure OpenAI call fails.
    """
    client = get_llm_client()
    chat_deployment = os.environ.get("AZURE_OPENAI_CHAT_DEPLOYMENT")

    if not chat_deployment:
        raise RuntimeError(
            "Missing AZURE_OPENAI_CHAT_DEPLOYMENT environment variable. "
            "Set it to your Azure OpenAI chat model deployment name."
        )

    # Format system prompt with subject name for refusal
    system_prompt = SYSTEM_PROMPT.replace("{subject_name}", subject_name)

    # Format user prompt with context
    user_prompt = f"""Context from your notes for {subject_name}:

{context_chunks}

---

Question: {question}

Answer strictly from the context above. If the context does not contain relevant information, respond exactly:
Not found in your notes for {subject_name}"""

    try:
        response = client.chat.completions.create(
            model=chat_deployment,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,  # Low temp for factual answers
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise RuntimeError(f"Azure OpenAI chat completion failed: {e}")


def is_refusal_response(answer: str, subject_name: str) -> bool:
    """
    Check if the generated answer is a refusal (exact format).

    Args:
        answer: Generated answer text.
        subject_name: Subject name for refusal format.

    Returns:
        True if answer matches exact refusal format.
    """
    expected_refusal = REFUSAL_TEMPLATE.format(subject_name=subject_name)
    return answer.strip() == expected_refusal.strip()
