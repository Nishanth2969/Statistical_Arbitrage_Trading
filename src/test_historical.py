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

# Sample historical match data
HISTORICAL_MATCHES = [
    {
        "id": "historical-1",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-10-04T19:00:00Z",
        "home_team": "Bayern Munich",
        "away_team": "Manchester United",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.55,
                    "d": 4.50,
                    "a": 6.00
                }
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.60,
                    "d": 4.30,
                    "a": 5.80
                }
            },
            {
                "key": "williamhill",
                "title": "William Hill",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.57,
                    "d": 4.40,
                    "a": 6.20
                }
            }
        ],
        "actual_result": "h",  # Home win
        "actual_score": "4-3"
    },
    {
        "id": "historical-2",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-10-04T19:00:00Z",
        "home_team": "Real Madrid",
        "away_team": "Manchester City",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 2.70,
                    "d": 3.40,
                    "a": 2.60
                }
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 2.75,
                    "d": 3.30,
                    "a": 2.65
                }
            },
            {
                "key": "williamhill",
                "title": "William Hill",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 2.80,
                    "d": 3.40,
                    "a": 2.50
                }
            }
        ],
        "actual_result": "d",  # Draw
        "actual_score": "3-3"
    },
    {
        "id": "historical-3",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-10-04T19:00:00Z",
        "home_team": "Paris Saint-Germain",
        "away_team": "Newcastle",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.40,
                    "d": 5.00,
                    "a": 7.50
                }
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.38,
                    "d": 5.20,
                    "a": 8.00
                }
            },
            {
                "key": "skybet",
                "title": "Sky Bet",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 1.36,
                    "d": 5.50,
                    "a": 8.50
                }
            }
        ],
        "actual_result": "a",  # Away win
        "actual_score": "1-4"
    },
    # Artificial arbitrage example
    {
        "id": "historical-4",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-10-04T19:00:00Z",
        "home_team": "Inter Milan",
        "away_team": "Barcelona",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 3.50,
                    "d": 3.00,
                    "a": 2.20
                }
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 3.40,
                    "d": 3.30,
                    "a": 2.10
                }
            },
            {
                "key": "betfair",
                "title": "Betfair",
                "last_update": "2023-10-04T18:00:00Z",
                "markets": {
                    "h": 3.60,
                    "d": 3.40,
                    "a": 2.15
                }
            }
        ],
        "actual_result": "h",  # Home win
        "actual_score": "2-0"
    }
]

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

def analyze_arbitrage_success(matches: List[Dict[str, Any]]) -> None:
    """Analyze if arbitrage opportunities would have been successful."""
    
    # Convert to Match objects
    match_objects = convert_to_match_objects(matches)
    
    # Initialize calculator
    calculator = ArbitrageCalculator(
        matches=match_objects,
        total_stake=100,
        threshold=0.98,
        min_profit=0.01
    )
    
    # Find opportunities
    opportunities = calculator.find_opportunities()
    
    print(f"Found {len(opportunities)} arbitrage opportunities in {len(match_objects)} historical matches.")
    
    # Analyze each match
    for i, match_data in enumerate(matches):
        match = match_objects[i]
        
        # Get best odds
        home_odds, home_bookie = calculator.get_best_odds(match, "h")
        draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
        away_odds, away_bookie = calculator.get_best_odds(match, "a")
        
        # Check for arbitrage
        is_arbitrage, profit, sum_recip = calculator.check_for_arbitrage([home_odds, draw_odds, away_odds])
        
        print(f"\n{'=' * 80}")
        print(f"{match.home_team} vs {match.away_team} - Actual Result: {match_data['actual_result']} ({match_data['actual_score']})")
        print(f"{'-' * 80}")
        
        # Calculate implied probabilities from odds
        home_prob = (1 / home_odds) / sum_recip if sum_recip > 0 else 0
        draw_prob = (1 / draw_odds) / sum_recip if sum_recip > 0 else 0
        away_prob = (1 / away_odds) / sum_recip if sum_recip > 0 else 0
        
        # Find highest implied probability
        market_prediction = "h" if home_prob > max(draw_prob, away_prob) else "d" if draw_prob > away_prob else "a"
        
        print(f"Market Prediction: {market_prediction} (Home: {home_prob:.1%}, Draw: {draw_prob:.1%}, Away: {away_prob:.1%})")
        print(f"Actual Result: {match_data['actual_result']}")
        
        if market_prediction == match_data["actual_result"]:
            print("Prediction was CORRECT")
        else:
            print("Prediction was INCORRECT")
        
        # Display arbitrage information if applicable
        if is_arbitrage:
            stakes, returns = calculator.calculate_stakes([home_odds, draw_odds, away_odds], 100)
            print(f"\nARBITRAGE OPPORTUNITY DETECTED!")
            print(f"Sum of Inverse Odds: {sum_recip:.4f}")
            print(f"Theoretical Profit: {profit * 100:.2f}%")
            print(f"Recommended Stakes: Home: {stakes[0]:.2f}, Draw: {stakes[1]:.2f}, Away: {stakes[2]:.2f}")
            
            # Find the actual outcome and calculate the return
            result_index = {"h": 0, "d": 1, "a": 2}[match_data["actual_result"]]
            result_odds = [home_odds, draw_odds, away_odds][result_index]
            result_stake = stakes[result_index]
            actual_return = result_stake * result_odds
            
            print(f"Actual Return: {actual_return:.2f} on {result_stake:.2f} stake for winning outcome")
            print(f"Other Stakes Lost: {100 - result_stake:.2f}")
            print(f"Net Profit/Loss: {actual_return - 100:.2f}")
            
            if actual_return > 100:
                print("Arbitrage was PROFITABLE")
            else:
                print("Arbitrage was UNPROFITABLE due to actual outcome")
        else:
            print(f"\nNo arbitrage opportunity (Sum of Inverse Odds: {sum_recip:.4f})")
            
            # Calculate what would have happened with best single bet
            result_index = {"h": 0, "d": 1, "a": 2}[match_data["actual_result"]]
            result_odds = [home_odds, draw_odds, away_odds][result_index]
            print(f"Best strategy would have been to bet on {match_data['actual_result']} at odds of {result_odds:.2f}")
            print(f"Return on 100 stake: {result_odds * 100:.2f} (Profit: {(result_odds - 1) * 100:.2f})")

if __name__ == "__main__":
    analyze_arbitrage_success(HISTORICAL_MATCHES) 