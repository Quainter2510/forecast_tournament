"""Async client for API-Football (v3.football.api-sports.io)."""
from datetime import date
import httpx
from app.config import settings

BASE_URL = settings.api_football_base_url
WC2026_LEAGUE_ID = 1  # FIFA World Cup league id in API-Football
WC2026_SEASON = 2026


def _headers() -> dict:
    return {
        "x-apisports-key": settings.api_football_key,
        "x-rapidapi-host": "v3.football.api-sports.io",
    }


async def fetch_fixtures(match_date: date | None = None) -> list[dict]:
    params = {"league": WC2026_LEAGUE_ID, "season": WC2026_SEASON}
    if match_date:
        params["date"] = match_date.isoformat()

    async with httpx.AsyncClient(base_url=BASE_URL, headers=_headers(), timeout=15) as client:
        resp = await client.get("/fixtures", params=params)
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", [])


async def fetch_fixture(fixture_id: int) -> dict | None:
    async with httpx.AsyncClient(base_url=BASE_URL, headers=_headers(), timeout=15) as client:
        resp = await client.get("/fixtures", params={"id": fixture_id})
        resp.raise_for_status()
        data = resp.json()
        rows = data.get("response", [])
        return rows[0] if rows else None


async def fetch_top_scorers() -> list[dict]:
    async with httpx.AsyncClient(base_url=BASE_URL, headers=_headers(), timeout=15) as client:
        resp = await client.get(
            "/players/topscorers",
            params={"league": WC2026_LEAGUE_ID, "season": WC2026_SEASON},
        )
        resp.raise_for_status()
        return resp.json().get("response", [])


async def search_players(query: str) -> list[dict]:
    async with httpx.AsyncClient(base_url=BASE_URL, headers=_headers(), timeout=15) as client:
        resp = await client.get(
            "/players",
            params={"search": query, "league": WC2026_LEAGUE_ID, "season": WC2026_SEASON},
        )
        resp.raise_for_status()
        return resp.json().get("response", [])


def parse_fixture(fixture: dict) -> dict:
    """Normalize API-Football fixture to our match schema."""
    f = fixture["fixture"]
    teams = fixture["teams"]
    goals = fixture.get("goals", {})
    status = f["status"]["short"]

    match_status = "scheduled"
    if status in ("1H", "HT", "2H", "ET", "P"):
        match_status = "live"
    elif status in ("FT", "AET", "PEN"):
        match_status = "finished"
    elif status in ("CANC", "ABD", "WO"):
        match_status = "cancelled"

    return {
        "api_football_id": f["id"],
        "kickoff_at": f["date"],
        "home_team": teams["home"]["name"],
        "away_team": teams["away"]["name"],
        "home_score_ft": goals.get("home"),
        "away_score_ft": goals.get("away"),
        "status": match_status,
        "stage": fixture.get("league", {}).get("round", "group"),
    }
