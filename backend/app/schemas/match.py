from datetime import date, datetime
from pydantic import BaseModel
from typing import Optional


class MatchDay(BaseModel):
    date: date
    match_count: int
    my_predictions_count: int


class MatchBase(BaseModel):
    home_team: str
    away_team: str
    kickoff_at: datetime
    match_date: date
    stage: str


class MatchCreate(MatchBase):
    api_football_id: Optional[int] = None


class MatchUpdate(BaseModel):
    home_team: Optional[str] = None
    away_team: Optional[str] = None
    kickoff_at: Optional[datetime] = None
    stage: Optional[str] = None


class MatchResultInput(BaseModel):
    home_score_ft: int
    away_score_ft: int


class MatchResponse(MatchBase):
    id: str
    api_football_id: Optional[int]
    home_score_ft: Optional[int]
    away_score_ft: Optional[int]
    status: str
    my_prediction: Optional["PredictionBrief"] = None

    model_config = {"from_attributes": True}


class PredictionBrief(BaseModel):
    predicted_home: int
    predicted_away: int
    points_awarded: Optional[int] = None
