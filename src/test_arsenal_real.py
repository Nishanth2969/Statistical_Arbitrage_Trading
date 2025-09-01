#!/usr/bin/env python3
import json
import datetime
from typing import List, Dict, Any
import logging
from src.models import Match, Bookmaker
from src.arbitrage import ArbitrageCalculator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Arsenal vs Real Madrid Champions League Quarter-Final match simulation
ARSENAL_REAL_MATCH = {
    "id": "arsenal-real-2024",
    "sport_key": "soccer_uefa_champs_league",
    "sport_title": "UEFA Champions League",
    "commence_time": "2024-04-08T19:00:00Z",
    "home_team": "Arsenal",
    "away_team": "Real Madrid",
    "bookmakers": [
        {
            "key": "bet365",
            "title": "Bet365",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.20,  # Arsenal win
                "d": 3.40,  # Draw
                "a": 3.20   # Real Madrid win
            }
        },
        {
            "key": "unibet",
            "title": "Unibet",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.25,  # Arsenal win
                "d": 3.35,  # Draw
                "a": 3.10   # Real Madrid win
            }
        },
        {
            "key": "williamhill",
            "title": "William Hill",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.10,  # Arsenal win
                "d": 3.50,  # Draw
                "a": 3.30   # Real Madrid win
            }
        },
        {
            "key": "skybet",
            "title": "Sky Bet",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.15,  # Arsenal win
                "d": 3.45,  # Draw
                "a": 3.25   # Real Madrid win
            }
        },
        {
            "key": "paddypower",
            "title": "Paddy Power",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.20,  # Arsenal win
                "d": 3.30,  # Draw
                "a": 3.15   # Real Madrid win
            }
        },
        {
            "key": "betfair",
            "title": "Betfair",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.18,  # Arsenal win
                "d": 3.50,  # Draw
                "a": 3.35   # Real Madrid win
            }
        }
    ]
}

# For comparison, let's create a scenario with a small arbitrage opportunity
ARSENAL_REAL_ARBITRAGE = {
    "id": "arsenal-real-2024-arb",
    "sport_key": "soccer_uefa_champs_league",
    "sport_title": "UEFA Champions League",
    "commence_time": "2024-04-08T19:00:00Z",
    "home_team": "Arsenal",
    "away_team": "Real Madrid",
    "bookmakers": [
        {
            "key": "bet365",
            "title": "Bet365",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.40,  # Arsenal win
                "d": 3.40,  # Draw
                "a": 3.20   # Real Madrid win
            }
        },
        {
            "key": "unibet",
            "title": "Unibet",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.25,  # Arsenal win
                "d": 3.35,  # Draw
                "a": 3.10   # Real Madrid win
            }
        },
        {
            "key": "williamhill",
            "title": "William Hill",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.30,  # Arsenal win
                "d": 3.50,  # Draw
                "a": 3.30   # Real Madrid win
            }
        },
        {
            "key": "skybet",
            "title": "Sky Bet",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.15,  # Arsenal win
                "d": 3.45,  # Draw
                "a": 3.25   # Real Madrid win
            }
        },
        {
            "key": "paddypower",
            "title": "Paddy Power",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.20,  # Arsenal win
                "d": 3.30,  # Draw
                "a": 3.35   # Real Madrid win
            }
        },
        {
            "key": "betfair",
            "title": "Betfair",
            "last_update": "2024-04-01T12:00:00Z",
            "markets": {
                "h": 2.18,  # Arsenal win
                "d": 3.50,  # Draw
                "a": 3.60   # Real Madrid win
            }
        }
    ]
}

def convert_to_match_objects(match_data: List[Dict[str, Any]]) -> List[Match]:
    """Convert raw match data to Match objects."""
    matches = []
    
    for data in match_data:
        bookmakers = []
        for bookie in data["bookmakers"]:
            bookmaker = Bookmaker(
                key=bookie["key"],
                title=bookie["title"],
                last_update=datetime.datetime.fromisoformat(bookie["last_update"]),
                markets=bookie["markets"]
            )
            bookmakers.append(bookmaker)
        
        match = Match(
            id=data["id"],
            sport_key=data["sport_key"],
            sport_title=data["sport_title"],
            commence_time=datetime.datetime.fromisoformat(data["commence_time"]),
            home_team=data["home_team"],
            away_team=data["away_team"],
            bookmakers=bookmakers
        )
        matches.append(match)
    
    return matches

def analyze_single_match(match_data):
    """Analyze a single match for arbitrage opportunities."""
    match_objects = convert_to_match_objects([match_data])
    match = match_objects[0]
    
    print(f"\n{'=' * 80}")
    print(f"{match.home_team} vs {match.away_team} - {match.commence_time.strftime('%Y-%m-%d %H:%M')}")
    print(f"{'-' * 80}")
    
    calculator = ArbitrageCalculator(
        matches=match_objects,
        total_stake=100,
        threshold=0.98,
        min_profit=0.001  # Very small to catch potential arbitrage
    )
    
    # Get best odds
    home_odds, home_bookie = calculator.get_best_odds(match, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
    away_odds, away_bookie = calculator.get_best_odds(match, "a")
    
    # Check for arbitrage
    is_arbitrage, profit, sum_recip = calculator.check_for_arbitrage([home_odds, draw_odds, away_odds])
    
    # Display best available odds
    print("Best Available Odds:")
    print(f"  Home Win: {home_odds:.2f} ({home_bookie})")
    print(f"  Draw: {draw_odds:.2f} ({draw_bookie})")
    print(f"  Away Win: {away_odds:.2f} ({away_bookie})")
    
    # Display arbitrage information
    arb_status = "Arbitrage opportunity!" if is_arbitrage else "No arbitrage"
    print(f"Arbitrage Status: {arb_status}")
    print(f"Sum of Inverse Odds: {sum_recip:.4f}")
    
    # Display implied probabilities
    home_prob = (1 / home_odds) * 100
    draw_prob = (1 / draw_odds) * 100
    away_prob = (1 / away_odds) * 100
    
    print("\nImplied Probabilities (before normalization):")
    print(f"  Home Win: {home_prob:.2f}%")
    print(f"  Draw: {draw_prob:.2f}%")
    print(f"  Away Win: {away_prob:.2f}%")
    print(f"  Total: {home_prob + draw_prob + away_prob:.2f}%")
    
    # Display normalized probabilities
    total_prob = home_prob + draw_prob + away_prob
    normalized_home = (home_prob / total_prob) * 100
    normalized_draw = (draw_prob / total_prob) * 100
    normalized_away = (away_prob / total_prob) * 100
    
    print("\nNormalized Probabilities (market's expectation):")
    print(f"  Home Win: {normalized_home:.2f}%")
    print(f"  Draw: {normalized_draw:.2f}%")
    print(f"  Away Win: {normalized_away:.2f}%")
    
    # Calculate stakes if there's an arbitrage opportunity
    if is_arbitrage:
        stakes, returns = calculator.calculate_stakes([home_odds, draw_odds, away_odds], 100)
        
        print("\nARBITRAGE OPPORTUNITY DETECTED!")
        print(f"Theoretical Profit: {profit * 100:.2f}%")
        print(f"Recommended Stakes (Total: 100 units):")
        print(f"  Home: {stakes[0]:.2f} units")
        print(f"  Draw: {stakes[1]:.2f} units")
        print(f"  Away: {stakes[2]:.2f} units")
        print(f"Expected Return: {returns:.2f} units (Profit: {profit * 100:.2f}%)")
    else:
        print("\nNo arbitrage opportunity - stakes not calculated.")
        
        # Best individual bet based on highest expected value
        market_odds = [home_odds, draw_odds, away_odds]
        normalized_probs = [normalized_home/100, normalized_draw/100, normalized_away/100]
        
        ev = [odds * prob for odds, prob in zip(market_odds, normalized_probs)]
        best_ev_index = ev.index(max(ev))
        outcome_names = ["Arsenal Win", "Draw", "Real Madrid Win"]
        
        print("\nBest Single Bet (based on expected value):")
        print(f"  Bet: {outcome_names[best_ev_index]}")
        print(f"  Odds: {market_odds[best_ev_index]:.2f}")
        print(f"  Expected Value: {ev[best_ev_index]:.4f}")
        
        if ev[best_ev_index] > 1.0:
            print(f"  This bet has positive expected value (potential value bet)")
        else:
            print(f"  This bet has neutral or negative expected value")

def main():
    """Analyze Arsenal vs Real Madrid match."""
    print("\nARSENAL VS REAL MADRID CHAMPIONS LEAGUE QUARTER-FINAL ANALYSIS")
    print("=" * 80)
    print("Scenario 1: Realistic Market Odds")
    analyze_single_match(ARSENAL_REAL_MATCH)
    
    print("\n\nScenario 2: With Potential Arbitrage Opportunity")
    print("=" * 80)
    analyze_single_match(ARSENAL_REAL_ARBITRAGE)
    
if __name__ == "__main__":
    main() 