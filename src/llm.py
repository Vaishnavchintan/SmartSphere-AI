"""
llm.py
------
Single place that decides which LLM backend powers the whole system.

Why this exists: real engineering teams (Microsoft included) rarely hardcode
a single model provider. Keeping this abstracted means we can swap
OpenAI -> Azure OpenAI -> local model with a one-line env change, and every
agent/tool downstream never has to know or care.
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, AzureChatOpenAI

load_dotenv()


def get_llm(temperature: float = 0.2):
    """Return a configured LangChain chat model based on LLM_PROVIDER."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "azure":
        return AzureChatOpenAI(
            azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview"),
            temperature=temperature,
        )

    # default: OpenAI
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        api_key=os.environ["OPENAI_API_KEY"],
        temperature=temperature,
    )
