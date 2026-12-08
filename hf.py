import os
import streamlit as st
from openai import OpenAI
from huggingface_hub import InferenceClient

GROQ_URL = "https://groq.com"
GROQ_MODELS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant"
]

HF_MODELS = [
    "Qwen/Qwen2.5-7B-Instruct",
    "meta-llama/Llama-3.1-8B-Instruct"
]

def generate_response(
    prompt: str,
    provider: str = "Groq",
    temperature: float = 0.3,
    max_tokens: int = 512,
    custom_key: str = ""
) -> str:
    env_var = "GROQ_API_KEY" if provider == "Groq" else "HF_API_KEY"
    key = custom_key.strip() or os.getenv(env_var)

    if not key:
        try:
            key = st.secrets.get(env_var, "")
        except Exception:
            key = ""

    if not key:
        return f"Error: Please configure your {provider} API key ({env_var}) in Streamlit Secrets or the sidebar."

    models = GROQ_MODELS if provider == "Groq" else HF_MODELS
    last_err = None

    for model in models:
        try:
            if provider == "Groq":
                client = OpenAI(api_key=key, base_url=GROQ_URL)
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content or "No response generated."
            else:
                client = InferenceClient(model=model, token=key)
                response = client.chat_completion(
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content or "No response generated."

        except Exception as e:
            last_err = e

    return (
        f"{provider} model failed.\n"
        f"Tried models: {models}\n"
        f"Error: {type(last_err).__name__}: {last_err}"
    )
