import pytest
from datetime import datetime
from unittest.mock import patch
from src.models import Match, Bookmaker, BestOdds, ArbitrageResult
from src.arbitrage import ArbitrageCalculator


def create_test_match():
    """Create a test match object with sample data."""
    bookmakers = [
        Bookmaker(
            key="bookmaker1",
            title="Bookmaker 1",
            last_update=datetime.now(),
            markets={"h": 2.0, "d": 3.5, "a": 4.0}
        ),
        Bookmaker(
            key="bookmaker2",
            title="Bookmaker 2",
            last_update=datetime.now(),
            markets={"h": 2.1, "d": 3.3, "a": 4.2}
        ),
        Bookmaker(
            key="bookmaker3",
            title="Bookmaker 3",
            last_update=datetime.now(),
            markets={"h": 1.9, "d": 3.6, "a": 3.9}
        ),
    ]
    
    return Match(
        id="match1",
        sport_key="soccer_uefa_champs_league",
        sport_title="UEFA Champions League",
        commence_time=datetime.now(),
        home_team="Home Team",
        away_team="Away Team",
        bookmakers=bookmakers
    )


@patch('src.arbitrage.TARGET_BOOKMAKERS', ["bookmaker1", "bookmaker2", "bookmaker3"])
def test_find_best_odds():
    """Test the best odds selection logic."""
    calculator = ArbitrageCalculator()
    match = create_test_match()
    
    best_odds = calculator.find_best_odds(match)
    
    assert isinstance(best_odds, BestOdds)
    assert best_odds.home_win == 2.1  # From bookmaker2
    assert best_odds.draw == 3.6      # From bookmaker3
    assert best_odds.away_win == 4.2  # From bookmaker2
    assert best_odds.home_win_bookmaker == "Bookmaker 2"
    assert best_odds.draw_bookmaker == "Bookmaker 3"
    assert best_odds.away_win_bookmaker == "Bookmaker 2"


@patch('src.arbitrage.TARGET_BOOKMAKERS', ["bookmaker1", "bookmaker2", "bookmaker3"])
def test_calculate_arbitrage_exists():
    """Test arbitrage calculation when arbitrage exists."""
    # Create a match with odds that create an arbitrage opportunity
    # For arbitrage to exist: 1/home + 1/draw + 1/away < 1
    # Let's use odds that satisfy this: 3.0, 4.0, 5.0
    # 1/3 + 1/4 + 1/5 = 0.333 + 0.25 + 0.2 = 0.783 < 1
    
    bookmakers = [
        Bookmaker(
            key="bookmaker1",
            title="Bookmaker 1",
            last_update=datetime.now(),
            markets={"h": 3.0, "d": 3.8, "a": 4.5}
        ),
        Bookmaker(
            key="bookmaker2",
            title="Bookmaker 2",
            last_update=datetime.now(),
            markets={"h": 2.9, "d": 4.0, "a": 4.8}
        ),
        Bookmaker(
            key="bookmaker3",
            title="Bookmaker 3",
            last_update=datetime.now(),
            markets={"h": 2.8, "d": 3.9, "a": 5.0}
        ),
    ]
    
    match = Match(
        id="arb_match",
        sport_key="soccer_uefa_champs_league",
        sport_title="UEFA Champions League",
        commence_time=datetime.now(),
        home_team="Home Team",
        away_team="Away Team",
        bookmakers=bookmakers
    )
    
    calculator = ArbitrageCalculator(total_stake=100)
    result = calculator.calculate_arbitrage(match)
    
    assert isinstance(result, ArbitrageResult)
    assert result.arbitrage_exists is True
    assert result.arbitrage_value < 1.0
    assert result.home_stake + result.draw_stake + result.away_stake == pytest.approx(100, 0.01)
    assert result.profit > 0


@patch('src.arbitrage.TARGET_BOOKMAKERS', ["bookmaker1", "bookmaker2", "bookmaker3"])
def test_calculate_arbitrage_not_exists():
    """Test arbitrage calculation when arbitrage doesn't exist."""
    # Create a match with odds that don't create an arbitrage opportunity
    # For no arbitrage: 1/home + 1/draw + 1/away >= 1
    # Let's use odds that satisfy this: 2.0, 3.0, 4.0
    # 1/2 + 1/3 + 1/4 = 0.5 + 0.333 + 0.25 = 1.083 > 1
    
    bookmakers = [
        Bookmaker(
            key="bookmaker1",
            title="Bookmaker 1",
            last_update=datetime.now(),
            markets={"h": 2.0, "d": 3.0, "a": 3.5}
        ),
        Bookmaker(
            key="bookmaker2",
            title="Bookmaker 2",
            last_update=datetime.now(),
            markets={"h": 1.9, "d": 2.9, "a": 3.8}
        ),
        Bookmaker(
            key="bookmaker3",
            title="Bookmaker 3",
            last_update=datetime.now(),
            markets={"h": 1.8, "d": 2.8, "a": 4.0}
        ),
    ]
    
    match = Match(
        id="no_arb_match",
        sport_key="soccer_uefa_champs_league",
        sport_title="UEFA Champions League",
        commence_time=datetime.now(),
        home_team="Home Team",
        away_team="Away Team",
        bookmakers=bookmakers
    )
    
    calculator = ArbitrageCalculator(total_stake=100)
    result = calculator.calculate_arbitrage(match)
    
    assert isinstance(result, ArbitrageResult)
    assert result.arbitrage_exists is False
    assert result.arbitrage_value >= 1.0
    assert result.profit == 0 