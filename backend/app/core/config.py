from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):
    """
    Application settings.
    """

    APP_NAME: str = "Enterprise AgentBench"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ---------- OpenAI ----------

    OPENAI_API_KEY: str | None = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    # ---------- Google Gemini ----------

    GEMINI_API_KEY: str | None = None

    # ---------- Groq ----------

    GROQ_API_KEY: str | None = None

    # ---------- Tavily ----------

    TAVILY_API_KEY: str | None = None

    # ---------- Default Provider ----------

    DEFAULT_LLM_PROVIDER: str = "groq"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )


settings = Settings()