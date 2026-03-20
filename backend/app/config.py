from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
	openai_api_key: str = Field(alias="OPENAI_API_KEY")
	openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
	database_url: str = Field(default="sqlite:///./frs.db", alias="DATABASE_URL")
	upload_dir: str = Field(default="uploads", alias="UPLOAD_DIR")

	class Config:
		env_file = ".env"
		case_sensitive = False


settings = Settings()


