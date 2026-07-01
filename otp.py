from fastapi import HTTPException
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from .config import settings

_client = Client(settings.twilio_account_sid, settings.twilio_auth_token)

# Holds name <-> phone only long enough to greet the user after verification.
# Swap for Redis or a real user table in production.
_pending_names: dict[str, str] = {}


def send_otp(name: str, phone: str) -> None:
    _pending_names[phone] = name
    try:
        _client.verify.v2.services(settings.twilio_verify_service_sid).verifications.create(
            to=f"+91{phone}", channel="sms"
        )
    except TwilioRestException as exc:
        raise HTTPException(status_code=502, detail=f"Could not send OTP: {exc.msg}") from exc


def verify_otp(phone: str, code: str) -> str:
    try:
        result = _client.verify.v2.services(
            settings.twilio_verify_service_sid
        ).verification_checks.create(to=f"+91{phone}", code=code)
    except TwilioRestException as exc:
        raise HTTPException(status_code=502, detail=f"Could not verify OTP: {exc.msg}") from exc

    if result.status != "approved":
        raise HTTPException(status_code=400, detail="Incorrect or expired code.")

    return _pending_names.pop(phone, "there")
