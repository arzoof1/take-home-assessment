from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    google_search_api_key: str
    google_search_engine_id: str = ""
    database_url: str = "sqlite:///./seo_agent.db"
    default_word_count: int = 1500
    default_language: str = "en"
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.7
    groq_max_tokens: int = 8192
    min_word_count: int = 500
    max_word_count: int = 5000
    target_keyword_density_min: float = 0.01
    target_keyword_density_max: float = 0.02
    meta_description_min_length: int = 150
    meta_description_max_length: int = 160
    max_retries: int = 3
    retry_delay: float = 1.0
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
