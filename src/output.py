from typing import List
from datetime import datetime
import logging
from src.models import ArbitrageResult

# Set up logging
logger = logging.getLogger(__name__)


class OutputFormatter:
    """
    Formats and displays arbitrage results to the user.
    """
    
    @staticmethod
    def format_date(dt: datetime) -> str:
        """Format a datetime object for display."""
        return dt.strftime("%Y-%m-%d %H:%M")
    
    @staticmethod
    def format_match_header(result: ArbitrageResult) -> str:
        """Format the header for a match result display."""
        match_time = OutputFormatter.format_date(result.commence_time)
        return f"\n{'=' * 80}\n{result.home_team} vs {result.away_team} - {match_time}\n{'-' * 80}"
    
    @staticmethod
    def format_odds_section(result: ArbitrageResult) -> str:
        """Format the odds section of the result display."""
        best_odds = result.best_odds
        
        return (
            f"\nBest Available Odds:\n"
            f"  Home Win: {best_odds.home_win:.2f} ({best_odds.home_win_bookmaker})\n"
            f"  Draw: {best_odds.draw:.2f} ({best_odds.draw_bookmaker})\n"
            f"  Away Win: {best_odds.away_win:.2f} ({best_odds.away_win_bookmaker})"
        )
    
    @staticmethod
    def format_arbitrage_section(result: ArbitrageResult) -> str:
        """Format the arbitrage section of the result display."""
        arb_status = "OPPORTUNITY FOUND!" if result.arbitrage_exists else "No arbitrage"
        
        # Add color to the status if terminal supports it
        if result.arbitrage_exists:
            arb_status = f"\033[92m{arb_status}\033[0m"  # Green
        else:
            arb_status = f"\033[91m{arb_status}\033[0m"  # Red
        
        return (
            f"\nArbitrage Status: {arb_status}\n"
            f"Sum of Inverse Odds: {result.arbitrage_value:.4f}"
        )
    
    @staticmethod
    def format_stakes_section(result: ArbitrageResult) -> str:
        """Format the stakes section of the result display."""
        if not result.arbitrage_exists:
            return "\nNo arbitrage opportunity - stakes not calculated."
        
        return (
            f"\nRecommended Stakes (Total: ${result.total_stake:.2f}):\n"
            f"  Home Win: ${result.home_stake:.2f}\n"
            f"  Draw: ${result.draw_stake:.2f}\n"
            f"  Away Win: ${result.away_stake:.2f}\n"
            f"\nGuaranteed Profit: ${result.profit:.2f} ({result.profit_percentage:.2f}%)"
        )
    
    @staticmethod
    def display_result(result: ArbitrageResult) -> None:
        """
        Display a single arbitrage result to the console.
        
        Args:
            result: ArbitrageResult object to display
        """
        header = OutputFormatter.format_match_header(result)
        odds = OutputFormatter.format_odds_section(result)
        arbitrage = OutputFormatter.format_arbitrage_section(result)
        stakes = OutputFormatter.format_stakes_section(result)
        
        print(f"{header}{odds}{arbitrage}{stakes}")
    
    @staticmethod
    def display_results(results: List[ArbitrageResult], show_all: bool = False) -> None:
        """
        Display a list of arbitrage results to the console.
        
        Args:
            results: List of ArbitrageResult objects to display
            show_all: Whether to show all results or only arbitrage opportunities
        """
        if not results:
            print("\nNo matches found.")
            return
        
        # Count opportunities
        opportunities = [r for r in results if r.arbitrage_exists]
        
        print(f"\nFound {len(results)} matches with {len(opportunities)} arbitrage opportunities.")
        
        # Display results
        for result in results:
            if show_all or result.arbitrage_exists:
                OutputFormatter.display_result(result)
        
        # Summary
        if opportunities:
            best = max(opportunities, key=lambda x: x.profit_percentage)
            print(f"\nBest opportunity: {best.home_team} vs {best.away_team} "
                  f"with {best.profit_percentage:.2f}% profit")
        else:
            print("\nNo arbitrage opportunities found in these matches.")
    
    @staticmethod
    def display_error(message: str) -> None:
        """
        Display an error message to the console.
        
        Args:
            message: Error message to display
        """
        print(f"\n\033[91mERROR: {message}\033[0m")
        logger.error(message) 