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

# Sample arbitrage opportunities with different outcomes
ARBITRAGE_EXAMPLES = [
    # Example 1: Clear arbitrage (home win)
    {
        "id": "arb-1",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-11-01T19:00:00Z",
        "home_team": "Liverpool",
        "away_team": "Real Madrid",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.60,
                    "d": 3.00,
                    "a": 3.30
                }
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.50,
                    "d": 4.00,
                    "a": 2.80
                }
            },
            {
                "key": "betfair",
                "title": "Betfair",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.40,
                    "d": 3.20,
                    "a": 4.00
                }
            }
        ],
        "actual_result": "h",  # Home win
        "actual_score": "2-1"
    },
    # Example 2: Clear arbitrage (draw)
    {
        "id": "arb-2",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-11-01T19:00:00Z",
        "home_team": "Barcelona",
        "away_team": "Bayern Munich",
        "bookmakers": [
            {
                "key": "skybet",
                "title": "Sky Bet",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 3.00,
                    "d": 3.70,
                    "a": 2.90
                }
            },
            {
                "key": "williamhill",
                "title": "William Hill",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.70,
                    "d": 4.30,
                    "a": 2.60
                }
            },
            {
                "key": "paddypower",
                "title": "Paddy Power",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 3.20,
                    "d": 3.60,
                    "a": 2.80
                }
            }
        ],
        "actual_result": "d",  # Draw
        "actual_score": "1-1"
    },
    # Example 3: Clear arbitrage (away win)
    {
        "id": "arb-3",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-11-01T19:00:00Z",
        "home_team": "AC Milan",
        "away_team": "Manchester City",
        "bookmakers": [
            {
                "key": "coral",
                "title": "Coral",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 4.00,
                    "d": 3.70,
                    "a": 1.90
                }
            },
            {
                "key": "ladbrokes",
                "title": "Ladbrokes",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 3.80,
                    "d": 4.00,
                    "a": 1.85
                }
            },
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 4.20,
                    "d": 3.80,
                    "a": 1.92
                }
            }
        ],
        "actual_result": "a",  # Away win
        "actual_score": "0-3"
    },
    # Example 4: Borderline arbitrage (home win)
    {
        "id": "arb-4",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-11-01T19:00:00Z",
        "home_team": "Juventus",
        "away_team": "PSG",
        "bookmakers": [
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.40,
                    "d": 3.50,
                    "a": 3.10
                }
            },
            {
                "key": "betfair",
                "title": "Betfair",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.35,
                    "d": 3.60,
                    "a": 2.90
                }
            },
            {
                "key": "williamhill",
                "title": "William Hill",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 2.50,
                    "d": 3.40,
                    "a": 3.00
                }
            }
        ],
        "actual_result": "h",  # Home win
        "actual_score": "2-0"
    },
    # Example 5: Manipulated arbitrage with extreme odds (away win)
    {
        "id": "arb-5",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": "2023-11-01T19:00:00Z",
        "home_team": "Dortmund",
        "away_team": "Chelsea",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 3.00,
                    "d": 8.00,
                    "a": 1.70
                }
            },
            {
                "key": "skybet",
                "title": "Sky Bet",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 10.00,
                    "d": 3.50,
                    "a": 1.75
                }
            },
            {
                "key": "betfair",
                "title": "Betfair",
                "last_update": "2023-11-01T18:00:00Z",
                "markets": {
                    "h": 3.50,
                    "d": 4.00,
                    "a": 2.20
                }
            }
        ],
        "actual_result": "a",  # Away win
        "actual_score": "1-3"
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

def test_arbitrage_effectiveness():
    """Test the effectiveness of our arbitrage detection and betting strategy."""
    match_objects = convert_to_match_objects(ARBITRAGE_EXAMPLES)
    
    # Create calculator with different thresholds
    thresholds = [1.0, 0.99, 0.98, 0.97, 0.96]
    
    print("ARBITRAGE EFFECTIVENESS TEST\n")
    print("Testing with different arbitrage thresholds:")
    
    for threshold in thresholds:
        calculator = ArbitrageCalculator(
            matches=match_objects,
            total_stake=100,
            threshold=threshold,
            min_profit=0.001  # Very small to catch all opportunities
        )
        
        opportunities = calculator.find_opportunities()
        
        print(f"\nThreshold {threshold:.2f}: Found {len(opportunities)}/{len(match_objects)} arbitrage opportunities")
        
        # Track profitability
        total_profit = 0
        successful_arbs = 0
        
        for i, match_data in enumerate(ARBITRAGE_EXAMPLES):
            match = match_objects[i]
            
            # Get best odds
            home_odds, _ = calculator.get_best_odds(match, "h")
            draw_odds, _ = calculator.get_best_odds(match, "d")
            away_odds, _ = calculator.get_best_odds(match, "a")
            
            is_arbitrage, profit, sum_recip = calculator.check_for_arbitrage([home_odds, draw_odds, away_odds])
            
            if is_arbitrage:
                # Calculate stakes and actual return
                stakes, expected_return = calculator.calculate_stakes([home_odds, draw_odds, away_odds], 100)
                
                # Find actual outcome and return
                result_index = {"h": 0, "d": 1, "a": 2}[match_data["actual_result"]]
                result_odds = [home_odds, draw_odds, away_odds][result_index]
                result_stake = stakes[result_index]
                actual_return = result_stake * result_odds
                
                # Calculate profit/loss
                net_profit_loss = actual_return - 100
                total_profit += net_profit_loss
                
                if net_profit_loss > 0:
                    successful_arbs += 1
                
                print(f"  {match.home_team} vs {match.away_team}: " 
                      f"{'PROFIT' if net_profit_loss > 0 else 'LOSS'} of {net_profit_loss:.2f} "
                      f"(Expected: {(expected_return - 100):.2f}, Actual: {net_profit_loss:.2f})")
        
        if len(opportunities) > 0:
            print(f"  Success Rate: {successful_arbs}/{len(opportunities)} ({successful_arbs/len(opportunities):.0%})")
            print(f"  Average Profit per Opportunity: {total_profit/len(opportunities):.2f}")
            print(f"  Total Profit across all Opportunities: {total_profit:.2f}")
    
    # Detailed analysis of each match
    print("\n\nDETAILED MATCH ANALYSIS")
    
    calculator = ArbitrageCalculator(
        matches=match_objects,
        total_stake=100,
        threshold=0.98
    )
    
    for i, match_data in enumerate(ARBITRAGE_EXAMPLES):
        match = match_objects[i]
        
        # Get best odds
        home_odds, home_bookie = calculator.get_best_odds(match, "h")
        draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
        away_odds, away_bookie = calculator.get_best_odds(match, "a")
        
        is_arbitrage, profit, sum_recip = calculator.check_for_arbitrage([home_odds, draw_odds, away_odds])
        
        print(f"\n{'=' * 80}")
        print(f"{match.home_team} vs {match.away_team} - Actual Result: {match_data['actual_result']} ({match_data['actual_score']})")
        print(f"{'-' * 80}")
        print(f"Best Home Odds: {home_odds:.2f} ({home_bookie})")
        print(f"Best Draw Odds: {draw_odds:.2f} ({draw_bookie})")
        print(f"Best Away Odds: {away_odds:.2f} ({away_bookie})")
        print(f"Sum of Inverse Odds: {sum_recip:.4f}")
        
        if is_arbitrage:
            stakes, expected_return = calculator.calculate_stakes([home_odds, draw_odds, away_odds], 100)
            
            print("\nARBITRAGE OPPORTUNITY DETECTED!")
            print(f"Theoretical Profit: {profit * 100:.2f}%")
            print(f"Recommended Stakes:")
            print(f"  Home: {stakes[0]:.2f} units ({stakes[0] * home_odds:.2f} return)")
            print(f"  Draw: {stakes[1]:.2f} units ({stakes[1] * draw_odds:.2f} return)")
            print(f"  Away: {stakes[2]:.2f} units ({stakes[2] * away_odds:.2f} return)")
            
            # Find actual outcome and calculate return
            result_index = {"h": 0, "d": 1, "a": 2}[match_data["actual_result"]]
            result_odds = [home_odds, draw_odds, away_odds][result_index]
            result_stake = stakes[result_index]
            actual_return = result_stake * result_odds
            
            print(f"\nActual Outcome: {match_data['actual_result']} ({match_data['actual_score']})")
            print(f"Return from Winning Bet: {actual_return:.2f} on {result_stake:.2f} stake")
            print(f"Other Stakes Lost: {100 - result_stake:.2f}")
            print(f"Net Profit/Loss: {actual_return - 100:.2f}")
            
            if actual_return > 100:
                print("RESULT: Arbitrage was PROFITABLE!")
            else:
                print("RESULT: Arbitrage was UNPROFITABLE due to actual outcome")
        else:
            print("\nNo arbitrage opportunity detected with threshold 0.98")
        
if __name__ == "__main__":
    test_arbitrage_effectiveness() 