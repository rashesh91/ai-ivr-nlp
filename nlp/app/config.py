from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "mistral:7b"
    whisper_url: str = "http://localhost:8001"
    confidence_threshold: float = 0.65
    fallback_language: str = "english"
    fallback_intent: str = "general_inquiry"
    max_detection_log: int = 500

    class Config:
        env_file = ".env"


settings = Settings()
