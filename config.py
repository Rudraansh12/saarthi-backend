from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Twilio Verify (OTP)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_verify_service_sid: str = ""

    # Google Places
    google_places_api_key: str = ""

    # Allowed origins for the frontend calling this API
    cors_origins: list[str] = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()
