"""Telegram Login Widget verification (not standard OAuth redirect)."""
import hashlib
import hmac
import time
from typing import Any

from app.config import settings


def verify_telegram_widget(data: dict[str, Any]) -> bool:
    """
    Verify Telegram Login Widget data.
    hash = HMAC-SHA256(sorted_fields_string, SHA256(bot_token))
    auth_date must be no older than 86400 seconds.
    """
    received_hash = data.get("hash")
    if not received_hash:
        return False

    auth_date = data.get("auth_date")
    if not auth_date:
        return False

    if time.time() - int(auth_date) > 86400:
        return False

    # Build check string: sorted key=value pairs (excluding hash)
    check_fields = {k: v for k, v in data.items() if k != "hash"}
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(check_fields.items()))

    secret_key = hashlib.sha256(settings.telegram_bot_token.encode()).digest()
    expected_hash = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()

    return hmac.compare_digest(expected_hash, received_hash)


def extract_profile(data: dict[str, Any]) -> dict:
    return {
        "provider_user_id": str(data["id"]),
        "display_name": data.get("first_name", "") + (" " + data.get("last_name", "") if data.get("last_name") else ""),
        "avatar_url": data.get("photo_url"),
    }
