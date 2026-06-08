from pydantic import BaseModel, Field
from typing import Literal


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_new_user: bool = False


class NicknameUpdate(BaseModel):
    nickname: str = Field(min_length=3, max_length=24)


class TournamentJoinRequest(BaseModel):
    password: str


class UserProfile(BaseModel):
    id: str
    nickname: str
    avatar_url: str | None
    system_role: str
    tournament_role: str | None

    model_config = {"from_attributes": True}


class TelegramAuthData(BaseModel):
    id: int
    first_name: str
    last_name: str | None = None
    username: str | None = None
    photo_url: str | None = None
    auth_date: int
    hash: str
