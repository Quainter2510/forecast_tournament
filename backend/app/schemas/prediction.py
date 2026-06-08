from pydantic import BaseModel, Field
from typing import Optional


class PredictionInput(BaseModel):
    match_id: str
    home: int = Field(ge=0, le=20)
    away: int = Field(ge=0, le=20)


class PredictionBatchRequest(BaseModel):
    predictions: list[PredictionInput]


class PredictionResult(BaseModel):
    match_id: str
    status: str  # "saved" | "rejected"
    reason: Optional[str] = None


class PredictionBatchResponse(BaseModel):
    results: list[PredictionResult]


class MyPrediction(BaseModel):
    id: str
    match_id: str
    predicted_home: int
    predicted_away: int
    points_awarded: Optional[int]
    is_exact: Optional[bool]

    model_config = {"from_attributes": True}


class TourPoints(BaseModel):
    date: str
    points: int
    exact_count: int


class ParticipantPrediction(BaseModel):
    user_id: str
    nickname: str
    avatar_url: Optional[str]
    predicted_home: int
    predicted_away: int
    points_awarded: Optional[int]
    is_me: bool = False


class SpecialPredictionRequest(BaseModel):
    champion_team: Optional[str] = None
    top_scorer_name: Optional[str] = None
    top_scorer_api_id: Optional[int] = None


class SpecialPredictionResponse(BaseModel):
    id: str
    user_id: str
    champion_team: Optional[str]
    top_scorer_name: Optional[str]
    top_scorer_api_id: Optional[int]
    champion_points: Optional[int]
    scorer_points: Optional[int]
    is_locked: bool = False

    model_config = {"from_attributes": True}


class ScorerResultRequest(BaseModel):
    player_api_id: int
    player_name: str
