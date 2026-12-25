"""Factory for initializing he configured LLM provider"""

import os

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq
from langchain_together import ChatTogether

load_dotenv()

def get_chat_model() -> BaseChatModel:
    """Create a chat model based on environment configuration."""
    
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    model_name = os.getenv("LLM_MODEL")
    
    if not model_name:
        raise ValueError("LLM_MODEL is not configured in .env")
        
    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        
        if not api_key:
            raise ValueError("GROQ_API_KEY is missing from .env")
            
        return ChatGroq(model=model_name, api_key=api_key)
        
    elif provider == "together":
        api_key = os.getenv("TOGETHER_API_KEY")
        
        if not api_key:
            raise ValueError("TOGETHER_API_KEY is missing from .env")
            
        return ChatTogether(model=model_name, api_key=api_key)
        
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}. Choose 'groq' or 'together'.")
