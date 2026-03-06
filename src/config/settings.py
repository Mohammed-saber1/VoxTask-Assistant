from pydantic_settings import BaseSettings

class VapiSettings(BaseSettings):
    vapi_api_key: str | None = None
    vapi_public_key: str | None = None
    vapi_api_url: str = "https://api.vapi.ai"

    class Config:
        env_file = ".env"
        extra = "ignore"

class OllamaSettings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    class Config:
        env_file = ".env"
        extra = "ignore"