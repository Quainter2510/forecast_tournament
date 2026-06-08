import httpx
from app.config import settings

AUTHORIZE_URL = "https://oauth.yandex.ru/authorize"
TOKEN_URL = "https://oauth.yandex.ru/token"
USER_INFO_URL = "https://login.yandex.ru/info"


def get_authorize_url(state: str) -> str:
    params = {
        "response_type": "code",
        "client_id": settings.yandex_client_id,
        "redirect_uri": settings.yandex_redirect_uri,
        "scope": "login:info login:email login:avatar",
        "state": state,
        "force_confirm": "yes",
    }
    query = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{AUTHORIZE_URL}?{query}"


async def exchange_code(code: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": settings.yandex_client_id,
                "client_secret": settings.yandex_client_secret,
                "redirect_uri": settings.yandex_redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        resp.raise_for_status()
        return resp.json()


async def get_user_info(access_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            USER_INFO_URL,
            headers={"Authorization": f"OAuth {access_token}"},
            params={"format": "json"},
        )
        resp.raise_for_status()
        return resp.json()


def extract_profile(user_info: dict) -> dict:
    avatar_id = user_info.get("default_avatar_id")
    avatar_url = (
        f"https://avatars.mds.yandex.net/get-yapic/{avatar_id}/islands-200"
        if avatar_id
        else None
    )
    return {
        "provider_user_id": str(user_info["id"]),
        "display_name": user_info.get("display_name") or user_info.get("login", ""),
        "avatar_url": avatar_url,
    }
