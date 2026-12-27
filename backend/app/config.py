from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "TrustBridge AI"
    environment: str = "development"
    port: int = 8080

    # Google Cloud / Vertex AI
    google_genai_use_enterprise: str = "1"
    google_cloud_project: str = ""
    google_cloud_location: str = "global"
    gemini_model: str = "gemini-2.5-flash"

    # Storage paths
    data_dir: str = "./backend/data"
    upload_dir: str = "./backend/uploads"

    # Cost & Quota Controls
    max_output_tokens: int = 2048
    max_evidence_text_chars: int = 8000
    max_tool_call_steps: int = 8
    max_gemini_retries: int = 2
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MB
    high_value_threshold_pkr: float = 10000.0
    rate_limit_requests_per_minute: int = 60

    @property
    def db_path(self) -> Path:
        p = Path(self.data_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p / "trustbridge.db"

    @property
    def upload_path(self) -> Path:
        p = Path(self.upload_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
