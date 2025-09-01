#!/usr/bin/env python3
import json
import datetime
import time
import logging
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Any, Tuple
from src.models import Match, Bookmaker
from src.arbitrage import ArbitrageCalculator
from src.test_arsenal_real import ARSENAL_REAL_MATCH, ARSENAL_REAL_ARBITRAGE, convert_to_match_objects

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_match_for_arbitrage(match_data: Dict[str, Any], min_profit: float = 0.001) -> Tuple[bool, float, List[float], float]:
    """
    Analyze a match for arbitrage opportunities.
    
    Args:
        match_data: The match data dictionary
        min_profit: Minimum profit threshold to consider an arbitrage opportunity
        
    Returns:
        Tuple containing (is_arbitrage, profit_percentage, stakes, expected_return)
    """
    match_objects = convert_to_match_objects([match_data])
    match = match_objects[0]
    
    calculator = ArbitrageCalculator(
        matches=match_objects,
        total_stake=100,
        threshold=0.98,
        min_profit=min_profit
    )
    
    # Get best odds
    home_odds, home_bookie = calculator.get_best_odds(match, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
    away_odds, away_bookie = calculator.get_best_odds(match, "a")
    
    # Check for arbitrage
    is_arbitrage, profit, sum_recip = calculator.check_for_arbitrage([home_odds, draw_odds, away_odds])
    
    # Get recommended stakes if it's an arbitrage opportunity
    if is_arbitrage and profit >= min_profit:
        stakes, expected_return = calculator.calculate_stakes([home_odds, draw_odds, away_odds], 100)
    else:
        stakes = [0, 0, 0]
        expected_return = 0
    
    return is_arbitrage, profit, stakes, expected_return

def analyze_value_betting(match_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Analyze value betting opportunities in the match.
    
    Args:
        match_data: The match data dictionary
        
    Returns:
        List of potential value betting opportunities
    """
    match_objects = convert_to_match_objects([match_data])
    match = match_objects[0]
    
    calculator = ArbitrageCalculator(matches=match_objects)
    
    # Get best odds
    home_odds, home_bookie = calculator.get_best_odds(match, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
    away_odds, away_bookie = calculator.get_best_odds(match, "a")
    
    # Calculate implied probabilities
    sum_recip = (1/home_odds) + (1/draw_odds) + (1/away_odds)
    
    # Normalize probabilities
    norm_home_prob = (1/home_odds) / sum_recip
    norm_draw_prob = (1/draw_odds) / sum_recip
    norm_away_prob = (1/away_odds) / sum_recip
    
    # Calculate expected values
    home_ev = home_odds * norm_home_prob
    draw_ev = draw_odds * norm_draw_prob
    away_ev = away_odds * norm_away_prob
    
    # Results
    value_bets = []
    
    if home_ev > 1.0:
        value_bets.append({
            "bet_type": "Home Win",
            "team": match.home_team,
            "odds": home_odds,
            "bookmaker": home_bookie,
            "implied_prob": norm_home_prob,
            "expected_value": home_ev,
            "value": (home_ev - 1) * 100  # Value as percentage advantage
        })
    
    if draw_ev > 1.0:
        value_bets.append({
            "bet_type": "Draw",
            "team": "N/A",
            "odds": draw_odds,
            "bookmaker": draw_bookie,
            "implied_prob": norm_draw_prob,
            "expected_value": draw_ev,
            "value": (draw_ev - 1) * 100
        })
    
    if away_ev > 1.0:
        value_bets.append({
            "bet_type": "Away Win",
            "team": match.away_team,
            "odds": away_odds,
            "bookmaker": away_bookie,
            "implied_prob": norm_away_prob,
            "expected_value": away_ev,
            "value": (away_ev - 1) * 100
        })
    
    return value_bets

def perform_odds_sensitivity_analysis(match_data: Dict[str, Any], odds_range: float = 0.2, steps: int = 10) -> Dict[str, List[float]]:
    """
    Perform sensitivity analysis by varying odds for each outcome.
    
    Args:
        match_data: The match data dictionary
        odds_range: The range to adjust odds by (e.g., 0.2 means ±20%)
        steps: Number of steps in the analysis
        
    Returns:
        Dictionary of sensitivity results
    """
    match_objects = convert_to_match_objects([match_data])
    match = match_objects[0]
    
    calculator = ArbitrageCalculator(matches=match_objects)
    
    # Get best odds
    orig_home_odds, _ = calculator.get_best_odds(match, "h")
    orig_draw_odds, _ = calculator.get_best_odds(match, "d")
    orig_away_odds, _ = calculator.get_best_odds(match, "a")
    
    # Create sensitivity analysis ranges
    home_odds_range = np.linspace(orig_home_odds * (1 - odds_range), orig_home_odds * (1 + odds_range), steps)
    draw_odds_range = np.linspace(orig_draw_odds * (1 - odds_range), orig_draw_odds * (1 + odds_range), steps)
    away_odds_range = np.linspace(orig_away_odds * (1 - odds_range), orig_away_odds * (1 + odds_range), steps)
    
    # Results
    results = {
        "home_odds": [],
        "home_sum_reciprocals": [],
        "home_arbitrage": [],
        "draw_odds": [],
        "draw_sum_reciprocals": [],
        "draw_arbitrage": [],
        "away_odds": [],
        "away_sum_reciprocals": [],
        "away_arbitrage": []
    }
    
    # Analyze home odds sensitivity
    for home_odds in home_odds_range:
        is_arb, profit, _, _ = calculator.check_for_arbitrage([home_odds, orig_draw_odds, orig_away_odds])
        sum_recip = (1/home_odds) + (1/orig_draw_odds) + (1/orig_away_odds)
        
        results["home_odds"].append(home_odds)
        results["home_sum_reciprocals"].append(sum_recip)
        results["home_arbitrage"].append(1 if is_arb else 0)
    
    # Analyze draw odds sensitivity
    for draw_odds in draw_odds_range:
        is_arb, profit, _, _ = calculator.check_for_arbitrage([orig_home_odds, draw_odds, orig_away_odds])
        sum_recip = (1/orig_home_odds) + (1/draw_odds) + (1/orig_away_odds)
        
        results["draw_odds"].append(draw_odds)
        results["draw_sum_reciprocals"].append(sum_recip)
        results["draw_arbitrage"].append(1 if is_arb else 0)
    
    # Analyze away odds sensitivity
    for away_odds in away_odds_range:
        is_arb, profit, _, _ = calculator.check_for_arbitrage([orig_home_odds, orig_draw_odds, away_odds])
        sum_recip = (1/orig_home_odds) + (1/orig_draw_odds) + (1/away_odds)
        
        results["away_odds"].append(away_odds)
        results["away_sum_reciprocals"].append(sum_recip)
        results["away_arbitrage"].append(1 if is_arb else 0)
    
    return results

def display_comprehensive_analysis(real_match_data: Dict[str, Any], arbitrage_match_data: Dict[str, Any]):
    """
    Display comprehensive analysis of both match scenarios.
    
    Args:
        real_match_data: The realistic match data dictionary
        arbitrage_match_data: The match data with potential arbitrage
    """
    start_time = time.time()
    
    print("\n=== COMPREHENSIVE ARSENAL VS REAL MADRID ANALYSIS ===\n")
    
    # Convert match data to Match objects
    real_match_obj = convert_to_match_objects([real_match_data])[0]
    arb_match_obj = convert_to_match_objects([arbitrage_match_data])[0]
    
    print(f"Match: {real_match_obj.home_team} vs {real_match_obj.away_team}")
    print(f"Date: {real_match_obj.commence_time.strftime('%A, %B %d, %Y')}")
    print(f"Tournament: {real_match_obj.sport_title}")
    print(f"Available bookmakers: {len(real_match_obj.bookmakers)}")
    print(f"Analyzing both realistic odds and a scenario with potential arbitrage\n")
    
    # Analyze realistic scenario
    print("\n" + "=" * 80)
    print("SCENARIO 1: REALISTIC MARKET ODDS")
    print("-" * 80)
    
    # Check for arbitrage
    is_arb, profit, stakes, expected_return = analyze_match_for_arbitrage(real_match_data)
    
    calculator = ArbitrageCalculator(matches=[real_match_obj])
    
    # Get best odds
    home_odds, home_bookie = calculator.get_best_odds(real_match_obj, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(real_match_obj, "d")
    away_odds, away_bookie = calculator.get_best_odds(real_match_obj, "a")
    
    # Display best available odds
    print("Best Available Odds:")
    print(f"  Home Win: {home_odds:.2f} ({home_bookie})")
    print(f"  Draw: {draw_odds:.2f} ({draw_bookie})")
    print(f"  Away Win: {away_odds:.2f} ({away_bookie})")
    
    # Calculate sum of reciprocals
    sum_recip = (1/home_odds) + (1/draw_odds) + (1/away_odds)
    arb_status = "Yes" if is_arb else "No"
    
    print(f"Sum of Inverse Odds: {sum_recip:.4f}")
    print(f"Arbitrage Opportunity: {arb_status}")
    
    if is_arb:
        print(f"Theoretical Profit: {profit * 100:.2f}%")
        print("\nRecommended Stakes:")
        print(f"  Home: {stakes[0]:.2f} units")
        print(f"  Draw: {stakes[1]:.2f} units")
        print(f"  Away: {stakes[2]:.2f} units")
        print(f"Expected Return: {expected_return:.2f} units")
    
    # Value betting analysis
    value_bets = analyze_value_betting(real_match_data)
    
    print("\nValue Betting Analysis:")
    if value_bets:
        for bet in value_bets:
            print(f"  {bet['bet_type']} ({bet['bookmaker']}): Odds {bet['odds']:.2f}, Expected Value {bet['expected_value']:.4f}, Value {bet['value']:.2f}%")
    else:
        print("  No significant value betting opportunities found")
    
    # Normalized market probabilities
    home_prob = (1/home_odds) / sum_recip * 100
    draw_prob = (1/draw_odds) / sum_recip * 100
    away_prob = (1/away_odds) / sum_recip * 100
    
    print("\nMarket Prediction (Implied Probabilities):")
    print(f"  Arsenal Win: {home_prob:.1f}%")
    print(f"  Draw: {draw_prob:.1f}%")
    print(f"  Real Madrid Win: {away_prob:.1f}%")
    
    print("\nBookmaker Margin: {:.2f}%".format((sum_recip - 1) * 100))
    
    # Analyze arbitrage scenario
    print("\n" + "=" * 80)
    print("SCENARIO 2: WITH POTENTIAL ARBITRAGE OPPORTUNITY")
    print("-" * 80)
    
    # Check for arbitrage
    is_arb, profit, stakes, expected_return = analyze_match_for_arbitrage(arbitrage_match_data)
    
    calculator = ArbitrageCalculator(matches=[arb_match_obj])
    
    # Get best odds
    home_odds, home_bookie = calculator.get_best_odds(arb_match_obj, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(arb_match_obj, "d")
    away_odds, away_bookie = calculator.get_best_odds(arb_match_obj, "a")
    
    # Display best available odds
    print("Best Available Odds:")
    print(f"  Home Win: {home_odds:.2f} ({home_bookie})")
    print(f"  Draw: {draw_odds:.2f} ({draw_bookie})")
    print(f"  Away Win: {away_odds:.2f} ({away_bookie})")
    
    # Calculate sum of reciprocals
    sum_recip = (1/home_odds) + (1/draw_odds) + (1/away_odds)
    arb_status = "Yes" if is_arb else "No"
    
    print(f"Sum of Inverse Odds: {sum_recip:.4f}")
    print(f"Arbitrage Opportunity: {arb_status}")
    
    if is_arb:
        print(f"Theoretical Profit: {profit * 100:.2f}%")
        print("\nRecommended Stakes:")
        print(f"  Home: {stakes[0]:.2f} units")
        print(f"  Draw: {stakes[1]:.2f} units")
        print(f"  Away: {stakes[2]:.2f} units")
        print(f"Expected Return: {expected_return:.2f} units")
        
        print("\nPotential Profit by Outcome:")
        print(f"  If Arsenal Wins: {stakes[0] * home_odds - 100:.2f} units")
        print(f"  If Draw: {stakes[1] * draw_odds - 100:.2f} units")
        print(f"  If Real Madrid Wins: {stakes[2] * away_odds - 100:.2f} units")
    
    # Normalized market probabilities
    home_prob = (1/home_odds) / sum_recip * 100
    draw_prob = (1/draw_odds) / sum_recip * 100
    away_prob = (1/away_odds) / sum_recip * 100
    
    print("\nMarket Prediction (Implied Probabilities):")
    print(f"  Arsenal Win: {home_prob:.1f}%")
    print(f"  Draw: {draw_prob:.1f}%")
    print(f"  Real Madrid Win: {away_prob:.1f}%")
    
    print("\nBookmaker Margin: {:.2f}%".format((sum_recip - 1) * 100))
    
    # Show how close the realistic scenario is to arbitrage
    print("\n" + "=" * 80)
    print("SENSITIVITY ANALYSIS - REALISTIC SCENARIO")
    print("-" * 80)
    
    # Calculate how much odds would need to change for arbitrage
    home_adjusted = 1 / (1 - ((1/draw_odds) + (1/away_odds)))
    draw_adjusted = 1 / (1 - ((1/home_odds) + (1/away_odds)))
    away_adjusted = 1 / (1 - ((1/home_odds) + (1/draw_odds)))
    
    # Get current best odds
    calculator = ArbitrageCalculator(matches=[real_match_obj])
    home_odds, _ = calculator.get_best_odds(real_match_obj, "h")
    draw_odds, _ = calculator.get_best_odds(real_match_obj, "d")
    away_odds, _ = calculator.get_best_odds(real_match_obj, "a")
    
    print("Current odds vs. minimum odds needed for arbitrage:")
    print(f"  Home Win: {home_odds:.2f} (Need: {home_adjusted:.2f}, Difference: {home_adjusted - home_odds:.2f})")
    print(f"  Draw: {draw_odds:.2f} (Need: {draw_adjusted:.2f}, Difference: {draw_adjusted - draw_odds:.2f})")
    print(f"  Away Win: {away_odds:.2f} (Need: {away_adjusted:.2f}, Difference: {away_adjusted - away_odds:.2f})")
    
    print("\nClosest to arbitrage:")
    odds_diffs = [
        ("Home", (home_adjusted - home_odds) / home_odds * 100),
        ("Draw", (draw_adjusted - draw_odds) / draw_odds * 100),
        ("Away", (away_adjusted - away_odds) / away_odds * 100)
    ]
    
    closest = min(odds_diffs, key=lambda x: abs(x[1]))
    print(f"  {closest[0]} odds need to improve by {closest[1]:.2f}% to reach arbitrage")
    
    print(f"\nAnalysis completed in {time.time() - start_time:.2f} seconds\n")

if __name__ == "__main__":
    # Run comprehensive analysis
    display_comprehensive_analysis(ARSENAL_REAL_MATCH, ARSENAL_REAL_ARBITRAGE) 