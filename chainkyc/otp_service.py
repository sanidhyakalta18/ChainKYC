from __future__ import annotations

import os
import random
import time
from typing import Dict

from twilio.rest import Client

from .config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER


_otp_store: Dict[str, Dict[str, float]] = {}
_OTP_TTL_SECONDS = 300.0  # 5 minutes


def _get_twilio_client() -> Client:
    if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN):
        raise RuntimeError("Twilio credentials are not configured in environment variables.")
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def generate_otp(phone_number: str) -> str:
    otp = f"{random.randint(0, 999999):06d}"
    now = time.time()
    _otp_store[phone_number] = {"otp": otp, "timestamp": now}
    return otp


def send_otp_via_twilio(phone_number: str) -> str:
    """
    Generate and send OTP via Twilio SMS.
    Returns the OTP for logging/testing (do not expose to users in production).
    """
    otp = generate_otp(phone_number)
    body = f"Your ChainKYC OTP is: {otp}"

    client = _get_twilio_client()
    client.messages.create(
        body=body,
        from_=TWILIO_FROM_NUMBER,
        to=phone_number,
    )

    return otp


def verify_otp(phone_number: str, otp: str) -> bool:
    entry = _otp_store.get(phone_number)
    if not entry:
        return False

    if time.time() - entry["timestamp"] > _OTP_TTL_SECONDS:
        _otp_store.pop(phone_number, None)
        return False

    if entry["otp"] == otp:
        _otp_store.pop(phone_number, None)
        return True

    return False

