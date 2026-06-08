from pydantic import BaseModel
from typing import Optional


class LeaderboardEntry(BaseModel):
    place: int
    user_id: str
    nickname: str
    avatar_url: Optional[str]
    total_points: int
    exact_scores_count: int
    is_me: bool = False


class LeaderboardResponse(BaseModel):
    entries: list[LeaderboardEntry]


class MyStanding(BaseModel):
    place: int
    total_points: int
    exact_scores_count: int
