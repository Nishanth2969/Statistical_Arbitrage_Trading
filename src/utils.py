import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import argparse
from config.settings import (
    TOTAL_STAKE, TARGET_BOOKMAKERS, MIN_ARBITRAGE_THRESHOLD,
    CHAMPIONS_LEAGUE_ONLY
)

# Set up logging
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Champions League Arbitrage Betting Optimizer")
    
    parser.add_argument(
        "--stake", 
        type=float, 
        default=TOTAL_STAKE,
        help=f"Total stake amount (default: {TOTAL_STAKE})"
    )
    
    parser.add_argument(
        "--threshold", 
        type=float, 
        default=MIN_ARBITRAGE_THRESHOLD,
        help=f"Arbitrage threshold (default: {MIN_ARBITRAGE_THRESHOLD})"
    )
    
    parser.add_argument(
        "--bookmakers", 
        type=str, 
        nargs="+",
        help="Target bookmakers (default: as defined in settings)"
    )
    
    parser.add_argument(
        "--show-all", 
        action="store_true",
        help="Show all matches, not just arbitrage opportunities"
    )
    
    parser.add_argument(
        "--champions-league-only", 
        action="store_true",
        default=CHAMPIONS_LEAGUE_ONLY,
        help="Only show Champions League matches"
    )
    
    parser.add_argument(
        "--save", 
        action="store_true", 
        help="Save results to a file"
    )
    
    return parser.parse_args()


def save_results_to_file(data: List[Dict[str, Any]], filename: Optional[str] = None) -> str:
    """
    Save arbitrage results to a JSON file.
    
    Args:
        data: List of arbitrage results (converted to dict)
        filename: Custom filename (optional)
        
    Returns:
        Path to the saved file
    """
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"arbitrage_results_{timestamp}.json"
    
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    filepath = os.path.join("data", filename)
    
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Results saved to {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Error saving results: {str(e)}")
        return ""


def convert_results_to_dict(results: List[Any]) -> List[Dict[str, Any]]:
    """
    Convert a list of objects to a list of dictionaries for serialization.
    
    Args:
        results: List of objects to convert
        
    Returns:
        List of dictionaries
    """
    serializable_results = []
    
    for result in results:
        # Convert dataclass/object to dict
        if hasattr(result, "__dict__"):
            # Handle nested objects
            result_dict = {}
            for key, value in result.__dict__.items():
                if hasattr(value, "__dict__"):
                    result_dict[key] = value.__dict__
                else:
                    result_dict[key] = value
            serializable_results.append(result_dict)
        else:
            # Already a dict
            serializable_results.append(result)
    
    return serializable_results 