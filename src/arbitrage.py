from typing import List, Tuple, Dict, Set, Optional
import logging
from config.settings import TOTAL_STAKE, MIN_ARBITRAGE_THRESHOLD, TARGET_BOOKMAKERS
from src.models import Match, BestOdds, ArbitrageResult

# Set up logging
logger = logging.getLogger(__name__)


class ArbitrageCalculator:
    """
    Calculator for finding arbitrage opportunities and optimal bet sizing.
    """
    
    def __init__(self, matches: List[Match] = None, total_stake: float = TOTAL_STAKE, 
                 threshold: float = MIN_ARBITRAGE_THRESHOLD, min_profit: float = 0.01,
                 target_bookmakers: List[str] = None):
        """
        Initialize the arbitrage calculator.
        
        Args:
            matches: List of matches to analyze
            total_stake: Total amount to stake across all outcomes
            threshold: Threshold below which arbitrage opportunities exist
            min_profit: Minimum profit percentage to consider an arbitrage opportunity
            target_bookmakers: List of bookmakers to consider (None = all)
        """
        self.matches = matches or []
        self.total_stake = total_stake
        self.threshold = threshold
        self.min_profit = min_profit
        self.target_bookmakers = target_bookmakers or TARGET_BOOKMAKERS
        self._opportunities = []
    
    def get_best_odds(self, match: Match, outcome_type: str) -> Tuple[float, str]:
        """
        Get the best odds for a specific outcome type (h, d, a) for a match.
        
        Args:
            match: Match object
            outcome_type: Outcome type ('h' for home, 'd' for draw, 'a' for away)
            
        Returns:
            Tuple of (best_odds, bookmaker_name)
        """
        best_odds = 1.0  # Default minimum odds
        best_bookie = "N/A"
        
        for bookmaker in match.bookmakers:
            if outcome_type in bookmaker.markets:
                odds = bookmaker.markets[outcome_type]
                if odds > best_odds:
                    best_odds = odds
                    best_bookie = bookmaker.title
        
        return best_odds, best_bookie
    
    def check_for_arbitrage(self, odds: List[float]) -> Tuple[bool, float, float]:
        """
        Check if a set of odds offers an arbitrage opportunity.
        
        Args:
            odds: List of odds [home, draw, away]
            
        Returns:
            Tuple of (is_arbitrage, profit_percentage, sum_of_reciprocals)
        """
        # Calculate sum of reciprocals
        sum_reciprocals = sum(1/odds[i] for i in range(len(odds)) if odds[i] > 0)
        
        # Check if arbitrage exists
        is_arbitrage = sum_reciprocals < 1.0
        
        # Calculate profit percentage
        profit = (1.0 / sum_reciprocals) - 1.0 if sum_reciprocals > 0 else 0.0
        
        return is_arbitrage, profit, sum_reciprocals
    
    def calculate_stakes(self, odds: List[float], total_stake: float = 100.0) -> Tuple[List[float], float]:
        """
        Calculate optimal stakes for a set of odds.
        
        Args:
            odds: List of odds [home, draw, away]
            total_stake: Total stake to distribute
            
        Returns:
            Tuple of (stakes_list, expected_return)
        """
        # Calculate sum of reciprocals
        sum_reciprocals = sum(1/odds[i] for i in range(len(odds)) if odds[i] > 0)
        
        # Calculate stakes
        stakes = [(total_stake * (1/odds[i]) / sum_reciprocals) for i in range(len(odds))]
        
        # Calculate expected return
        expected_return = stakes[0] * odds[0] if odds[0] > 0 else 0.0
        
        return stakes, expected_return
    
    def find_opportunities(self) -> List[Match]:
        """
        Find all matches with arbitrage opportunities.
        
        Returns:
            List of Match objects with arbitrage opportunities
        """
        if self._opportunities and len(self._opportunities) > 0:
            return self._opportunities
        
        opportunities = []
        
        for match in self.matches:
            home_odds, _ = self.get_best_odds(match, "h")
            draw_odds, _ = self.get_best_odds(match, "d")
            away_odds, _ = self.get_best_odds(match, "a")
            
            is_arbitrage, profit, sum_recip = self.check_for_arbitrage([home_odds, draw_odds, away_odds])
            
            # Log the check
            logger.debug(f"Checking {match.home_team} vs {match.away_team}: " +
                        f"Arbitrage: {is_arbitrage}, Sum: {sum_recip:.4f}, Profit: {profit:.4f}")
            
            if is_arbitrage and profit >= self.min_profit:
                logger.info(f"Found arbitrage opportunity: {match.home_team} vs {match.away_team} " +
                           f"with {profit:.4f} profit")
                opportunities.append(match)
        
        self._opportunities = opportunities
        return opportunities
    
    def find_best_odds(self, match: Match) -> BestOdds:
        """
        Find the best available odds for each outcome across all bookmakers.
        
        Args:
            match: Match object with bookmaker data
            
        Returns:
            BestOdds object with highest odds for each outcome
        """
        best_home, home_bookie = self.get_best_odds(match, "h")
        best_draw, draw_bookie = self.get_best_odds(match, "d")
        best_away, away_bookie = self.get_best_odds(match, "a")
        
        return BestOdds(
            home_win=best_home,
            draw=best_draw,
            away_win=best_away,
            home_win_bookmaker=home_bookie,
            draw_bookmaker=draw_bookie,
            away_win_bookmaker=away_bookie
        )
    
    def calculate_arbitrage(self, match: Match) -> ArbitrageResult:
        """
        Calculate if arbitrage exists and optimal bet distribution.
        
        Args:
            match: Match object with bookmaker data
            
        Returns:
            ArbitrageResult with details on arbitrage status and optimal bet sizing
        """
        best_odds = self.find_best_odds(match)
        
        # Check if we have valid odds for all outcomes
        if best_odds.home_win <= 1.0 or best_odds.draw <= 1.0 or best_odds.away_win <= 1.0:
            logger.warning(f"Invalid odds found for match {match.id}: "
                          f"Home: {best_odds.home_win}, Draw: {best_odds.draw}, Away: {best_odds.away_win}")
        
        # Calculate implied probabilities (inverse odds)
        home_prob = 1 / best_odds.home_win if best_odds.home_win > 0 else 0
        draw_prob = 1 / best_odds.draw if best_odds.draw > 0 else 0
        away_prob = 1 / best_odds.away_win if best_odds.away_win > 0 else 0
        
        # Sum of implied probabilities - if < 1, arbitrage exists
        total_prob = home_prob + draw_prob + away_prob
        arbitrage_exists = total_prob < self.threshold
        
        # Calculate stakes and potential profit
        home_stake = 0.0
        draw_stake = 0.0
        away_stake = 0.0
        profit = 0.0
        profit_percentage = 0.0
        
        if arbitrage_exists:
            # Calculate proportional stakes
            home_stake = (self.total_stake * home_prob) / total_prob
            draw_stake = (self.total_stake * draw_prob) / total_prob
            away_stake = (self.total_stake * away_prob) / total_prob
            
            # Verify all stakes sum to total stake
            actual_total = home_stake + draw_stake + away_stake
            if abs(actual_total - self.total_stake) > 0.01:
                # Correct for floating point errors
                adjustment = self.total_stake / actual_total
                home_stake *= adjustment
                draw_stake *= adjustment
                away_stake *= adjustment
            
            # Calculate guaranteed profit
            potential_return = home_stake * best_odds.home_win  # Should be the same for all outcomes
            profit = potential_return - self.total_stake
            profit_percentage = (profit / self.total_stake) * 100
        
        # Create result object
        result = ArbitrageResult(
            match_id=match.id,
            home_team=match.home_team,
            away_team=match.away_team,
            commence_time=match.commence_time,
            best_odds=best_odds,
            arbitrage_exists=arbitrage_exists,
            arbitrage_value=total_prob,
            home_stake=round(home_stake, 2),
            draw_stake=round(draw_stake, 2),
            away_stake=round(away_stake, 2),
            total_stake=self.total_stake,
            profit=round(profit, 2),
            profit_percentage=round(profit_percentage, 2)
        )
        
        return result
    
    def analyze_matches(self, matches: List[Match] = None) -> List[ArbitrageResult]:
        """
        Analyze a list of matches for arbitrage opportunities.
        
        Args:
            matches: List of Match objects (uses self.matches if None)
            
        Returns:
            List of ArbitrageResult objects
        """
        matches_to_analyze = matches if matches is not None else self.matches
        results = []
        
        for match in matches_to_analyze:
            arb_result = self.calculate_arbitrage(match)
            results.append(arb_result)
            
            if arb_result.arbitrage_exists:
                logger.info(f"Arbitrage opportunity found for {match.home_team} vs {match.away_team}")
        
        # Sort by profit percentage (descending)
        results.sort(key=lambda x: x.profit_percentage, reverse=True)
        
        return results 