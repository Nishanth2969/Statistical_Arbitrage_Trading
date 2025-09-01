#!/usr/bin/env python3
import logging
import time
import sys
from typing import List, Dict, Any, Optional
from src.api_client import OddsAPIClient, FootballAPIClient, APIError
from src.arbitrage import ArbitrageCalculator
from src.models import Match, ArbitrageResult
from src.output import OutputFormatter
from src.utils import parse_args, save_results_to_file, convert_results_to_dict
from config import settings
import argparse
from datetime import datetime

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Football Champions League Arbitrage Betting Optimizer")
    parser.add_argument("--champions-league-only", action="store_true", help="Only include Champions League matches")
    parser.add_argument("--show-all", action="store_true", help="Show all matches, not just those with arbitrage opportunities")
    return parser.parse_args()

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
            [home_odds, draw_odds, away_odds], 100  # Assuming 100 unit total stake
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
    """Main function to run the program."""
    start_time = time.time()
    logging.basicConfig(level=logging.INFO)
    
    # Parse command line arguments
    args = parse_args()
    
    # Set global settings based on command line arguments
    if args.champions_league_only:
        settings.CHAMPIONS_LEAGUE_ONLY = True
    if args.show_all:
        settings.ODDS_MARKETS = ["h2h"]
        settings.REGIONS = ["eu", "uk", "us"]
        settings.SHOW_ALL_MATCHES = True
    
    print("\n=== Champions League Arbitrage Betting Optimizer ===\n")
    print("Fetching latest odds data for Champions League football matches...\n")
    
    try:
        # Initialize API clients
        odds_api = OddsAPIClient()
        
        # Fetch matches from Odds API
        matches = odds_api.fetch_matches()
        
        if not matches:
            print("No matches found. This could be due to one of the following reasons:")
            print("1. Your API key may be invalid or has reached its request limit.")
            print("2. There are no active Champions League matches at the moment.")
            print("   - The Champions League might be in between seasons or matchdays.")
            print("   - The next Champions League matches might be scheduled for a future date.")
            print("\nCheck your API key and try again later when matches are scheduled.\n")
            return

        # Count Champions League matches
        cl_matches = sum(1 for match in matches if any(
            keyword in match.sport_key.lower() or keyword in match.sport_title.lower() 
            for keyword in settings.CHAMPIONS_LEAGUE_KEYWORDS
        ))
        
        if settings.CHAMPIONS_LEAGUE_ONLY and cl_matches == 0:
            print("\nNo Champions League matches were found at this time.")
            print("The UEFA Champions League might not be in season currently.")
            print("The next Champions League matches are typically scheduled during:")
            print("- Group/League Phase: September to December")
            print("- Knockout Phase: February to May")
            print("- Final: End of May/Early June\n")
            print("You are seeing other football matches instead.\n")
        
        logger.info(f"Found {len(matches)} matches")
        
        # Calculate arbitrage opportunities
        calculator = ArbitrageCalculator(matches, min_profit=0.0001)
        opportunities = calculator.find_opportunities()
        
        # Display results
        print(f"Found {len(matches)} matches with {len(opportunities)} arbitrage opportunities.")
        
        # Track real opportunities
        real_opportunities_found = 0
        
        for match in matches:
            if settings.SHOW_ALL_MATCHES or match in opportunities:
                is_opportunity = display_match_odds(match, calculator)
                if is_opportunity:
                    real_opportunities_found += 1
                
        if real_opportunities_found == 0:
            print("\nNo arbitrage opportunities found in these matches.")
        
        print(f"\nAnalysis completed in {time.time() - start_time:.2f} seconds\n")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        logger.error(f"Error in main execution: {str(e)}", exc_info=True)
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 