from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel


class Bookmaker(BaseModel):
    """Model for a bookmaker and their offered odds."""
    key: str
    title: str
    last_update: datetime
    markets: Dict[str, float]  # Market type to odds mapping (e.g., "h" -> 2.1)


class Match(BaseModel):
    """Model for a match with all related data."""
    id: str
    sport_key: str
    sport_title: str
    commence_time: datetime
    home_team: str
    away_team: str
    bookmakers: List[Bookmaker]


@dataclass
class BestOdds:
    """Contains the best available odds for each outcome."""
    home_win: float
    draw: float
    away_win: float
    home_win_bookmaker: str
    draw_bookmaker: str
    away_win_bookmaker: str


@dataclass
class ArbitrageResult:
    """Result of arbitrage calculations for a match."""
    match_id: str
    home_team: str
    away_team: str
    commence_time: datetime
    best_odds: BestOdds
    arbitrage_exists: bool
    arbitrage_value: float  # Sum of inverse odds
    home_stake: float
    draw_stake: float
    away_stake: float
    total_stake: float
    profit: float
    profit_percentage: float


class APIError(Exception):
    """Exception raised for API-related errors."""
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message) 