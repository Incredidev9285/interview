from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_env: str = Field(default='development', alias='APP_ENV')
    app_base_url: str = Field(default='http://localhost:8000', alias='APP_BASE_URL')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')

    twilio_account_sid: str = Field(default='', alias='TWILIO_ACCOUNT_SID')
    twilio_auth_token: str = Field(default='', alias='TWILIO_AUTH_TOKEN')
    twilio_number: str = Field(default='', alias='TWILIO_NUMBER')

    ghl_api_key: str = Field(default='', alias='GHL_API_KEY')
    ghl_location_id: str = Field(default='', alias='GHL_LOCATION_ID')
    ghl_base_url: str = Field(default='https://services.leadconnectorhq.com', alias='GHL_BASE_URL')

    openai_api_key: str = Field(default='', alias='OPENAI_API_KEY')
    openai_model: str = Field(default='gpt-4o-mini', alias='OPENAI_MODEL')

    database_url: str = Field(default='sqlite:///./assistant.db', alias='DATABASE_URL')
    enable_real_ghl: bool = Field(default=False, alias='ENABLE_REAL_GHL')
    enable_real_twilio: bool = Field(default=False, alias='ENABLE_REAL_TWILIO')
    enable_real_llm: bool = Field(default=False, alias='ENABLE_REAL_LLM')


settings = Settings()
