"""VK ID OAuth 2.1 (vk.com/dev/vkid_oauth2)"""
import httpx
from app.config import settings

AUTHORIZE_URL = "https://id.vk.com/authorize"
TOKEN_URL = "https://id.vk.com/oauth2/auth"
USER_INFO_URL = "https://id.vk.com/oauth2/user_info"


def get_authorize_url(state: str, code_challenge: str) -> str:
    """VK ID uses PKCE (code_challenge required)."""
    params = {
        "response_type": "code",
        "client_id": settings.vk_client_id,
        "redirect_uri": settings.vk_redirect_uri,
        "scope": "vkid.personal_info",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "s256",
    }
    query = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{AUTHORIZE_URL}?{query}"


async def exchange_code(code: str, code_verifier: str, device_id: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": settings.vk_client_id,
                "redirect_uri": settings.vk_redirect_uri,
                "code_verifier": code_verifier,
                "device_id": device_id,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        resp.raise_for_status()
        return resp.json()


async def get_user_info(access_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            USER_INFO_URL,
            data={"client_id": settings.vk_client_id},
            headers={"Authorization": f"Bearer {access_token}"},
        )
        resp.raise_for_status()
        return resp.json()


def extract_profile(user_info: dict) -> dict:
    user = user_info.get("user", user_info)
    avatar_url = user.get("avatar") or user.get("photo_200")
    first = user.get("first_name", "")
    last = user.get("last_name", "")
    display_name = f"{first} {last}".strip() or user.get("screen_name", "")
    return {
        "provider_user_id": str(user["user_id"]),
        "display_name": display_name,
        "avatar_url": avatar_url,
    }
