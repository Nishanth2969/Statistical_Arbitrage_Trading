class ArbitrageCalculator:
    """Calculator for finding arbitrage opportunities in football matches."""
    
    def __init__(self, min_profit=0.01):
        self.min_profit = min_profit
        
    def calculate_arbitrage(self, matches):
        """
        Calculate arbitrage opportunities for a list of matches.
        
        Args:
            matches: List of Match objects
            
        Returns:
            A list of dictionaries containing arbitrage opportunities
        """
        results = []
        
        for match in matches:
            # Find best available odds across all bookmakers
            best_home_odds = max(
                [b.markets[0]['outcomes'][0]['price'] for b in match.bookmakers]
            )
            best_draw_odds = max(
                [b.markets[0]['outcomes'][1]['price'] for b in match.bookmakers]
            )
            best_away_odds = max(
                [b.markets[0]['outcomes'][2]['price'] for b in match.bookmakers]
            )
            
            # Calculate if there's an arbitrage opportunity
            sum_reciprocals = (1/best_home_odds) + (1/best_draw_odds) + (1/best_away_odds)
            is_arbitrage = sum_reciprocals < 1.0
            profit = ((1.0 / sum_reciprocals) - 1.0) * 100 if is_arbitrage else 0
            
            # Only add matches with true arbitrage opportunities
            if is_arbitrage and profit >= self.min_profit:
                # Calculate optimal stakes
                home_stake = ((1/best_home_odds) / sum_reciprocals) * 100
                draw_stake = ((1/best_draw_odds) / sum_reciprocals) * 100
                away_stake = ((1/best_away_odds) / sum_reciprocals) * 100
                
                results.append({
                    'match': match,
                    'is_arbitrage': is_arbitrage,
                    'profit': profit,
                    'home_stake': home_stake,
                    'draw_stake': draw_stake,
                    'away_stake': away_stake,
                    'best_odds': {
                        'home': best_home_odds,
                        'draw': best_draw_odds,
                        'away': best_away_odds
                    }
                })
        
        return results 