from typing import List, Set
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_ignore_empty=True,
        extra="ignore"
    )

    # Kalshi
    kalshi_api_key: str = Field(default="", description="Optional API Key for Kalshi")
    kalshi_base_url: str = "https://api.elections.kalshi.com/trade-api/v2"
    
    # Textbelt
    textbelt_phone: str = Field(..., description="Phone number for SMS alerts")
    textbelt_key: str = Field(default="textbelt", description="Textbelt API key")
    
    # App Config
    poll_interval: int = 60
    
    # Expanded Defaults
    keywords: List[str] = [
        "AI", "Artificial Intelligence", "Machine Learning", "ML", 
        "Deep Learning", "Neural Network", "LLM", "Large Language Model", 
        "GPT", "Transformer", "Generative AI", "GenAI", "Chatbot", 
        "Agent", "Co-pilot", "Copilot", "Anthropic", "OpenAI", 
        "Meta AI", "Google Gemini", "Llama", "Claude", "Mistral", 
        "Hugging Face", "Nvidia", "H100", "GPU", "CUDA", 
        "Superintelligence", "AGI", "ASI", "Foundation Model", 
        "Diffusion Model", "Stable Diffusion", "Midjourney", "Sora", 
        "AutoGPT", "BabyAGI", "Reasoning Model", "O1", "DeepSeek",
        "Qwen", "Falcon", "Groq", "Cerebras", "TPU"
    ]
    
    seen_markets_file: str = "data/seen_markets.json"

settings = Settings()
