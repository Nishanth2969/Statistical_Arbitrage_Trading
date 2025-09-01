#!/usr/bin/env python3
import logging
import time
from typing import List
from src.models import Match, Bookmaker
from src.arbitrage import ArbitrageCalculator
import datetime
from src.test_arsenal_real import ARSENAL_REAL_MATCH, ARSENAL_REAL_ARBITRAGE, convert_to_match_objects

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def display_match_odds(match, calculator):
    """Display odds information for a match."""
    print("\n" + "=" * 80)
    print(f"{match.home_team} vs {match.away_team} - {match.commence_time.strftime('%Y-%m-%d %H:%M')}")
    print("-" * 80)
    
    # Find best available odds for this match
    home_odds, home_bookie = calculator.get_best_odds(match, "h")
    draw_odds, draw_bookie = calculator.get_best_odds(match, "d")
    away_odds, away_bookie = calculator.get_best_odds(match, "a")
    
    # Calculate arbitrage opportunity
    is_arbitrage, profit, sum_reciprocals = calculator.check_for_arbitrage(
        [home_odds, draw_odds, away_odds]
    )
    
    # Only consider it an arbitrage opportunity if profit is above minimum threshold
    is_real_opportunity = is_arbitrage and profit >= calculator.min_profit
    
    # Display best available odds
    print("Best Available Odds:")
    print(f"  Home Win: {home_odds:.2f} ({home_bookie})")
    print(f"  Draw: {draw_odds:.2f} ({draw_bookie})")
    print(f"  Away Win: {away_odds:.2f} ({away_bookie})")
    
    # Display arbitrage information
    arb_status = "Arbitrage opportunity!" if is_real_opportunity else "No arbitrage"
    print(f"Arbitrage Status: {arb_status}")
    print(f"Sum of Inverse Odds: {sum_reciprocals:.4f}")
    
    # Calculate and display stakes if there's an arbitrage opportunity
    if is_real_opportunity:
        stakes, returns = calculator.calculate_stakes(
            [home_odds, draw_odds, away_odds], 100  # Assuming a 100 unit total stake
        )
        print(f"\nRecommended Stakes (Total: 100 units):")
        print(f"  Home: {stakes[0]:.2f} units")
        print(f"  Draw: {stakes[1]:.2f} units")
        print(f"  Away: {stakes[2]:.2f} units")
        print(f"Expected Return: {returns:.2f} units (Profit: {profit * 100:.2f}%)")
    else:
        print("No arbitrage opportunity - stakes not calculated.")
    
    return is_real_opportunity

def main():
    """Main function to run the analysis."""
    start_time = time.time()
    
    print("\n=== Champions League Arbitrage Betting Optimizer - Arsenal vs Real Madrid ===\n")
    
    # Test with realistic odds first
    print("\nScenario 1: Realistic Market Odds")
    print("-" * 80)
    
    match_objects = convert_to_match_objects([ARSENAL_REAL_MATCH])
    
    # Calculate arbitrage opportunities
    calculator = ArbitrageCalculator(match_objects, min_profit=0.001)
    opportunities = calculator.find_opportunities()
    
    print(f"Found {len(match_objects)} matches with {len(opportunities)} arbitrage opportunities.")
    
    # Display match odds
    real_opportunities_found = 0
    for match in match_objects:
        is_opportunity = display_match_odds(match, calculator)
        if is_opportunity:
            real_opportunities_found += 1
    
    if real_opportunities_found == 0:
        print("\nNo arbitrage opportunities found in these matches.")
    
    # Now test with the manipulated odds that should have arbitrage
    print("\n\nScenario 2: With Potential Arbitrage Opportunity")
    print("-" * 80)
    
    match_objects_arb = convert_to_match_objects([ARSENAL_REAL_ARBITRAGE])
    
    # Calculate arbitrage opportunities
    calculator_arb = ArbitrageCalculator(match_objects_arb, min_profit=0.001)
    opportunities_arb = calculator_arb.find_opportunities()
    
    print(f"Found {len(match_objects_arb)} matches with {len(opportunities_arb)} arbitrage opportunities.")
    
    # Display match odds
    real_opportunities_found = 0
    for match in match_objects_arb:
        is_opportunity = display_match_odds(match, calculator_arb)
        if is_opportunity:
            real_opportunities_found += 1
    
    if real_opportunities_found == 0:
        print("\nNo arbitrage opportunities found in these matches.")
    
    print(f"\nAnalysis completed in {time.time() - start_time:.2f} seconds\n")

if __name__ == "__main__":
    main() 