# llm_config.py
# ─────────────────────────────────────────────
# Central LLM switcher
# Students only change the DEFAULT_PROVIDER line
# ─────────────────────────────────────────────

import os
from dotenv import load_dotenv

load_dotenv(override=True)  # reads API keys from .env file (overrides system variables)

# Primary LLM Provider
# Options: "groq" | "gemini" | "claude" | "ollama"
DEFAULT_PROVIDER = "groq"


def get_llm(provider: str = DEFAULT_PROVIDER):
    """
    Returns a LangChain-compatible chat model with automatic fallbacks.
    Every agent calls this function to get the LLM.
    If the primary provider fails, it will seamlessly fall back to other configured providers.
    """
    llms = {}
    
    # Initialize all providers that have valid API keys
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and groq_key != "your_groq_api_key_here":
        try:
            from langchain_groq import ChatGroq
            llms["groq"] = ChatGroq(model="openai/gpt-oss-120b", api_key=groq_key, temperature=0.3)
        except ImportError:
            pass

    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key and gemini_key != "your_gemini_api_key_here":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llms["gemini"] = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=gemini_key, temperature=0.3)
        except ImportError:
            pass

    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if anthropic_key and anthropic_key != "your_anthropic_api_key_here":
        try:
            from langchain_anthropic import ChatAnthropic
            llms["claude"] = ChatAnthropic(model="claude-sonnet-4-6", api_key=anthropic_key, temperature=0.3)
        except ImportError:
            pass

    if provider == "ollama":
        try:
            from langchain_ollama import ChatOllama
            llms["ollama"] = ChatOllama(model="llama3.1", temperature=0.3)
        except ImportError:
            pass

    if not llms:
        raise ValueError("No valid API keys found in .env file!")

    # If the requested provider isn't available, pick the first available one
    if provider not in llms:
        provider = list(llms.keys())[0]

    primary_llm = llms[provider]
    
    # Create a list of fallbacks (all other initialized models)
    fallbacks = [llm for name, llm in llms.items() if name != provider]
    
    if fallbacks:
        return primary_llm.with_fallbacks(fallbacks)
    
    return primary_llm