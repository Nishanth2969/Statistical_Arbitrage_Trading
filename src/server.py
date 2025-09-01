from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import logging
from datetime import datetime, timezone

# Import necessary modules from our existing code
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.arbitrage_calculator import ArbitrageCalculator
from src.match import Match, Bookmaker

app = Flask(__name__, static_folder="../frontend/build")
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Mock database of past matches for demonstration (last season)
PAST_MATCHES = {
    "Arsenal vs Real Madrid": { 
        "date": "2023-11-01", 
        "result": "2-1", 
        "winner": "Arsenal",
        "homeOdds": 2.40,
        "drawOdds": 3.50,
        "awayOdds": 3.20,
        "arbitrage": True,
        "profit": 2.02
    },
    "Manchester United vs Barcelona": { 
        "date": "2023-10-15", 
        "result": "1-1", 
        "winner": "Draw",
        "homeOdds": 2.70,
        "drawOdds": 3.30,
        "awayOdds": 2.80,
        "arbitrage": False,
        "profit": 0
    },
    "Liverpool vs Bayern Munich": { 
        "date": "2023-12-12", 
        "result": "0-3", 
        "winner": "Bayern Munich",
        "homeOdds": 2.10,
        "drawOdds": 3.40,
        "awayOdds": 3.50,
        "arbitrage": True,
        "profit": 1.42
    },
    "Chelsea vs Juventus": { 
        "date": "2023-09-20", 
        "result": "2-0", 
        "winner": "Chelsea",
        "homeOdds": 2.25,
        "drawOdds": 3.10,
        "awayOdds": 3.30,
        "arbitrage": False,
        "profit": 0
    },
    "PSG vs Manchester City": { 
        "date": "2023-09-28", 
        "result": "1-2", 
        "winner": "Manchester City",
        "homeOdds": 2.55,
        "drawOdds": 3.40,
        "awayOdds": 2.80,
        "arbitrage": False,
        "profit": 0
    },
    # Additional past matches from last season
    "Barcelona vs Bayern Munich": { 
        "date": "2023-10-04", 
        "result": "0-3", 
        "winner": "Bayern Munich",
        "homeOdds": 2.50,
        "drawOdds": 3.60,
        "awayOdds": 2.75,
        "arbitrage": True,
        "profit": 1.85
    },
    "Inter Milan vs Borussia Dortmund": { 
        "date": "2023-10-24", 
        "result": "1-0", 
        "winner": "Inter Milan",
        "homeOdds": 2.10,
        "drawOdds": 3.40,
        "awayOdds": 3.60,
        "arbitrage": False,
        "profit": 0
    },
    "Napoli vs Real Madrid": { 
        "date": "2023-10-03", 
        "result": "2-3", 
        "winner": "Real Madrid",
        "homeOdds": 2.90,
        "drawOdds": 3.40,
        "awayOdds": 2.45,
        "arbitrage": True,
        "profit": 1.20
    },
    "AC Milan vs PSG": { 
        "date": "2023-11-07", 
        "result": "2-1", 
        "winner": "AC Milan",
        "homeOdds": 2.75,
        "drawOdds": 3.40,
        "awayOdds": 2.60,
        "arbitrage": False,
        "profit": 0
    },
    "Atletico Madrid vs Lazio": { 
        "date": "2023-12-13", 
        "result": "2-0", 
        "winner": "Atletico Madrid",
        "homeOdds": 1.85,
        "drawOdds": 3.50,
        "awayOdds": 4.50,
        "arbitrage": False,
        "profit": 0
    },
    "Benfica vs Red Bull Salzburg": { 
        "date": "2023-09-20", 
        "result": "2-0", 
        "winner": "Benfica",
        "homeOdds": 1.75,
        "drawOdds": 3.80,
        "awayOdds": 4.60,
        "arbitrage": True,
        "profit": 1.15
    },
    "Celtic vs Feyenoord": { 
        "date": "2023-11-28", 
        "result": "2-1", 
        "winner": "Celtic",
        "homeOdds": 2.25,
        "drawOdds": 3.40,
        "awayOdds": 3.20,
        "arbitrage": False,
        "profit": 0
    },
    "Liverpool vs Real Madrid": { 
        "date": "2024-02-21", 
        "result": "0-1", 
        "winner": "Real Madrid",
        "homeOdds": 2.20,
        "drawOdds": 3.50,
        "awayOdds": 3.20,
        "arbitrage": True,
        "profit": 1.75
    },
    "Manchester City vs Inter Milan": { 
        "date": "2024-02-07", 
        "result": "3-1", 
        "winner": "Manchester City",
        "homeOdds": 1.65,
        "drawOdds": 3.90,
        "awayOdds": 5.20,
        "arbitrage": False,
        "profit": 0
    },
    "Porto vs Arsenal": { 
        "date": "2024-02-21", 
        "result": "1-0", 
        "winner": "Porto",
        "homeOdds": 3.60,
        "drawOdds": 3.30,
        "awayOdds": 2.10,
        "arbitrage": False,
        "profit": 0
    },
    "PSG vs Real Sociedad": { 
        "date": "2024-02-14", 
        "result": "2-0", 
        "winner": "PSG",
        "homeOdds": 1.75,
        "drawOdds": 3.75,
        "awayOdds": 4.80,
        "arbitrage": True,
        "profit": 1.30
    },
    "Napoli vs Barcelona": { 
        "date": "2024-02-21", 
        "result": "1-1", 
        "winner": "Draw",
        "homeOdds": 2.80,
        "drawOdds": 3.40,
        "awayOdds": 2.50,
        "arbitrage": False,
        "profit": 0
    },
    "PSV vs Borussia Dortmund": { 
        "date": "2024-02-20", 
        "result": "1-1", 
        "winner": "Draw",
        "homeOdds": 2.60,
        "drawOdds": 3.50,
        "awayOdds": 2.65,
        "arbitrage": True,
        "profit": 1.60
    }
}

# Scheduled future matches - key is match name, value is the date
SCHEDULED_MATCHES = {
    "Liverpool vs PSG": "2025-03-11",
    "Real Madrid vs Manchester City": "2025-02-19",
    "Bayern Munich vs Barcelona": "2025-03-05",
    "Juventus vs Arsenal": "2025-03-12",
    "Manchester United vs Atletico Madrid": "2025-02-27",
    "Chelsea vs Borussia Dortmund": "2025-04-02",
    "Tottenham vs Inter Milan": "2025-03-19",
    "Newcastle vs Ajax": "2025-04-09",
    "RB Leipzig vs Porto": "2025-03-26",
    "PSG vs Benfica": "2025-04-16",
    "Rangers vs Celtic": "2025-05-01",
    # Additional upcoming matches for this season
    "Arsenal vs Bayern Munich": "2025-04-03",
    "Barcelona vs Manchester City": "2025-04-10",
    "Atletico Madrid vs Juventus": "2025-04-17",
    "Borussia Dortmund vs Liverpool": "2025-03-13",
    "Real Madrid vs Inter Milan": "2025-03-06",
    "AC Milan vs Barcelona": "2025-03-20",
    "Napoli vs Bayern Munich": "2025-04-24",
    "PSG vs Chelsea": "2025-05-08",
    "Manchester United vs Real Madrid": "2025-05-15",
    "Benfica vs Juventus": "2025-04-23",
    "Sporting Lisbon vs Arsenal": "2025-04-30",
    "Bayer Leverkusen vs Liverpool": "2025-04-09",
    "Lille vs Manchester City": "2025-03-27",
    "Ajax vs Atletico Madrid": "2025-05-22",
    "Red Bull Salzburg vs Inter Milan": "2025-03-14",
    "Monaco vs Barcelona": "2025-04-30",
    "Porto vs Chelsea": "2025-05-07",
    "Shakhtar Donetsk vs PSG": "2025-03-07",
    "Galatasaray vs Bayern Munich": "2025-03-28",
    "Slavia Prague vs Manchester United": "2025-04-11",
    "Celtic vs AC Milan": "2025-05-15",
    "Young Boys vs Real Madrid": "2025-04-04",
    "Red Star Belgrade vs Napoli": "2025-03-21",
    "Atalanta vs Borussia Dortmund": "2025-05-09"
}

# Bookmakers we support
BOOKMAKERS = ["Bet365", "Betfair", "William Hill", "Unibet", "888sport", "Betway", "Ladbrokes", "Paddy Power"]

@app.route("/api/available-matches", methods=["GET"])
def get_available_matches():
    """
    Endpoint to get all available matches for selection
    Returns both past and scheduled future matches
    """
    try:
        matches = []
        
        # Get current date (without time component for accurate comparison)
        today = datetime.now().date()
        
        # Add past matches
        for match_key, match_data in PAST_MATCHES.items():
            teams = match_key.split(" vs ")
            if len(teams) == 2:
                # Parse the match date
                match_date = datetime.strptime(match_data["date"], "%Y-%m-%d").date()
                
                matches.append({
                    "homeTeam": teams[0],
                    "awayTeam": teams[1],
                    "date": match_data["date"],
                    "type": "past" if match_date < today else "future"
                })
        
        # Add scheduled future matches
        for match_key, match_date_str in SCHEDULED_MATCHES.items():
            teams = match_key.split(" vs ")
            if len(teams) == 2:
                # Parse the match date
                match_date = datetime.strptime(match_date_str, "%Y-%m-%d").date()
                
                matches.append({
                    "homeTeam": teams[0],
                    "awayTeam": teams[1],
                    "date": match_date_str,
                    "type": "past" if match_date < today else "future"
                })
        
        # Sort matches by date (most recent first)
        matches.sort(key=lambda x: x["date"], reverse=True)
        
        return jsonify({
            "success": True,
            "data": matches
        })
    
    except Exception as e:
        logger.error(f"Error retrieving available matches: {str(e)}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/match-analysis", methods=["POST"])
def analyze_match():
    """
    Endpoint to analyze a match for arbitrage opportunities
    """
    try:
        data = request.json
        home_team = data.get("homeTeam")
        away_team = data.get("awayTeam")
        match_date_str = data.get("matchDate")
        
        if not all([home_team, away_team, match_date_str]):
            return jsonify({"success": False, "error": "Missing required parameters"}), 400
        
        # Parse the date - strip any timezone info to make both naive datetimes
        try:
            # Remove timezone part if it exists
            if 'Z' in match_date_str:
                match_date_str = match_date_str.replace('Z', '')
            if '+' in match_date_str:
                match_date_str = match_date_str.split('+')[0]
            if 'T' in match_date_str:
                date_part = match_date_str.split('T')[0]
                time_part = match_date_str.split('T')[1]
                match_date_str = f"{date_part} {time_part}"
                
            match_date = datetime.fromisoformat(match_date_str)
            
            # Validate the date (ensure it's not too far in the past or future)
            current_date = datetime.now()
            years_difference = abs(current_date.year - match_date.year)
            
            if years_difference > 5:
                return jsonify({
                    "success": False, 
                    "error": f"Invalid date: Date is {'too far in the future' if match_date > current_date else 'too far in the past'}. Please select a date within 5 years of today."
                }), 400
                
            # Make sure date is not "invalid" (like February 30th, which would be corrected to March 2nd/3rd)
            original_date_parts = match_date_str.split('T')[0].split('-')
            if len(original_date_parts) == 3:
                original_year, original_month, original_day = original_date_parts
                if (int(original_month) != match_date.month or 
                    int(original_day) != match_date.day or
                    int(original_year) != match_date.year):
                    return jsonify({
                        "success": False,
                        "error": f"Invalid date: {original_year}-{original_month}-{original_day} is not a valid date."
                    }), 400
            
        except ValueError as e:
            # If date parsing fails, return an error
            logger.error(f"Date parsing error: {str(e)}")
            return jsonify({
                "success": False,
                "error": f"Invalid date format: {match_date_str}. Please use YYYY-MM-DD format."
            }), 400
            
        # Create date string in YYYY-MM-DD format for comparison
        match_date_formatted = match_date.strftime("%Y-%m-%d")
        current_date = datetime.now()
        
        # Check if it's a past match with known results
        match_key = f"{home_team} vs {away_team}"
        is_past_match = match_date < current_date

        # First, check if the requested match exists on the specified date
        if match_key in SCHEDULED_MATCHES:
            # Check if the date matches the scheduled date
            if match_date_formatted != SCHEDULED_MATCHES[match_key]:
                return jsonify({
                    "success": False,
                    "error": f"No match between {home_team} and {away_team} scheduled on {match_date_formatted}. This match is scheduled for {SCHEDULED_MATCHES[match_key]}."
                }), 400
        elif match_key in PAST_MATCHES:
            # For past matches, check if the date is correct
            if match_date_formatted != PAST_MATCHES[match_key]["date"]:
                return jsonify({
                    "success": False,
                    "error": f"No match between {home_team} and {away_team} took place on {match_date_formatted}. This match was played on {PAST_MATCHES[match_key]['date']}."
                }), 400
        else:
            # Check if the reverse match exists (away vs home)
            reverse_match_key = f"{away_team} vs {home_team}"
            if reverse_match_key in SCHEDULED_MATCHES:
                return jsonify({
                    "success": False,
                    "error": f"No match between {home_team} and {away_team} scheduled. Did you mean {reverse_match_key} on {SCHEDULED_MATCHES[reverse_match_key]}?"
                }), 400
            elif reverse_match_key in PAST_MATCHES:
                return jsonify({
                    "success": False,
                    "error": f"No match between {home_team} and {away_team} found. Did you mean {reverse_match_key} on {PAST_MATCHES[reverse_match_key]['date']}?"
                }), 400
            else:
                return jsonify({
                    "success": False,
                    "error": f"No match between {home_team} and {away_team} scheduled. Please check the team names and match date."
                }), 400
        
        # If we get here, the match exists and the date is correct
        # Process past match with known results
        if is_past_match and match_key in PAST_MATCHES:
            past_match = PAST_MATCHES[match_key]
            
            # Convert stored odds to match format for ArbitrageCalculator
            bookmakers = []
            
            # Create at least 3 bookmakers with slightly different odds
            bookmakers.append(Bookmaker(
                key="bookmaker1",
                title="Bet365",
                last_update=datetime.now().isoformat(),
                markets=[{
                    "key": "h2h",
                    "outcomes": [
                        {"name": home_team, "price": past_match["homeOdds"]},
                        {"name": "Draw", "price": past_match["drawOdds"]},
                        {"name": away_team, "price": past_match["awayOdds"]}
                    ]
                }]
            ))
            
            # Add slightly different odds for other bookmakers
            odds_variation = [0.05, -0.1, 0.15, -0.05]
            for i, bookie_name in enumerate(BOOKMAKERS[1:4]):
                var = odds_variation[i]
                bookmakers.append(Bookmaker(
                    key=f"bookmaker{i+2}",
                    title=bookie_name,
                    last_update=datetime.now().isoformat(),
                    markets=[{
                        "key": "h2h",
                        "outcomes": [
                            {"name": home_team, "price": past_match["homeOdds"] + var},
                            {"name": "Draw", "price": past_match["drawOdds"] + var},
                            {"name": away_team, "price": past_match["awayOdds"] + var}
                        ]
                    }]
                ))
            
            # Create match object
            match = Match(
                id=f"{home_team}-{away_team}",
                sport_key="soccer",
                sport_title="Soccer",
                commence_time=match_date.isoformat(),
                home_team=home_team,
                away_team=away_team,
                bookmakers=bookmakers
            )
            
            # Run arbitrage calculation
            calculator = ArbitrageCalculator()
            arb_result = calculator.calculate_arbitrage([match])
            
            # Get match analysis from arbitrage calculator
            if arb_result and len(arb_result) > 0:
                arb = arb_result[0]
                
                home_win_prob = round((1 / past_match["homeOdds"]) * 100)
                draw_prob = round((1 / past_match["drawOdds"]) * 100)
                away_win_prob = round((1 / past_match["awayOdds"]) * 100)
                
                return jsonify({
                    "success": True,
                    "data": {
                        "type": "past",
                        "homeTeam": home_team,
                        "awayTeam": away_team,
                        "matchDate": match_date.isoformat(),
                        "prediction": {
                            "homeWinProbability": home_win_prob,
                            "drawProbability": draw_prob,
                            "awayWinProbability": away_win_prob,
                            "predictedWinner": home_team if home_win_prob > away_win_prob else away_team
                        },
                        "actualResult": {
                            "score": past_match["result"],
                            "winner": past_match["winner"]
                        },
                        "odds": {
                            "homeWin": past_match["homeOdds"],
                            "draw": past_match["drawOdds"],
                            "awayWin": past_match["awayOdds"]
                        },
                        "arbitrage": {
                            "isArbitrage": past_match["arbitrage"],
                            "profit": past_match["profit"],
                            "homeStake": 40 + (5 * (past_match["profit"] / 3)),
                            "drawStake": 30 + (5 * (past_match["profit"] / 3)),
                            "awayStake": 30 + (5 * (past_match["profit"] / 3))
                        }
                    }
                })
        
        # For future or unknown past matches, generate simulated data
        # In a real app, this would call the odds API to get real odds
        
        # Generate simulated bookmakers with realistic odds that vary based on teams
        # Use a combination of team names for more unique randomization
        team_combo_hash = hash(f"{home_team}:{away_team}") 
        random_seed = (team_combo_hash % 100) / 100.0  # Between 0 and 1
        
        # Base odds on team names but with more variation
        home_win_prob = 30 + int((hash(home_team) % 100) * random_seed) % 50  # Between 30-80%
        away_win_prob = 30 + int((hash(away_team) % 100) * (1-random_seed)) % 50  # Between 30-80%
        
        # Adjust to make sure probabilities are balanced and don't exceed 100%
        if home_win_prob + away_win_prob > 95:
            total = home_win_prob + away_win_prob
            scale = 95 / total
            home_win_prob = round(home_win_prob * scale)
            away_win_prob = round(away_win_prob * scale)
            
        draw_prob = 100 - home_win_prob - away_win_prob
        
        # Ensure draw probability is reasonable (at least 5%)
        if draw_prob < 5:
            deficit = 5 - draw_prob
            # Take equally from home and away
            home_reduction = deficit // 2
            away_reduction = deficit - home_reduction
            home_win_prob -= home_reduction
            away_win_prob -= away_reduction
            draw_prob = 5
            
        # Convert probabilities to odds
        home_odds = round(100 / home_win_prob, 2)
        draw_odds = round(100 / draw_prob, 2)
        away_odds = round(100 / away_win_prob, 2)
        
        # Create bookmakers with more varied odds
        bookmakers = []
        # Use day of month as additional source of variation
        day_variation = int(match_date.day) % 10
        
        for i, bookie_name in enumerate(BOOKMAKERS[:4]):
            # Different bookmakers have different odds patterns
            var_patterns = [
                [-0.15, 0.1, 0.05],  # First bookmaker - better home odds
                [0.1, -0.2, 0.1],    # Second bookmaker - better draw odds
                [0.05, 0.05, -0.2],  # Third bookmaker - better away odds
                [-0.1, -0.1, 0.2]    # Fourth bookmaker - mixed pattern
            ]
            
            var_home = var_patterns[i][0] + (day_variation * 0.01)
            var_draw = var_patterns[i][1] + (day_variation * 0.005)
            var_away = var_patterns[i][2] + (day_variation * 0.008)
            
            # Add a small margin for the bookmaker
            margin = 1.04 + (i * 0.01) + (random_seed * 0.02)
            
            bookmakers.append(Bookmaker(
                key=f"bookmaker{i+1}",
                title=bookie_name,
                last_update=datetime.now().isoformat(),
                markets=[{
                    "key": "h2h",
                    "outcomes": [
                        {"name": home_team, "price": round(home_odds * margin + var_home, 2)},
                        {"name": "Draw", "price": round(draw_odds * margin + var_draw, 2)},
                        {"name": away_team, "price": round(away_odds * margin + var_away, 2)}
                    ]
                }]
            ))
        
        # Create a match object
        match = Match(
            id=f"{home_team}-{away_team}",
            sport_key="soccer",
            sport_title="Soccer",
            commence_time=match_date.isoformat(),
            home_team=home_team,
            away_team=away_team,
            bookmakers=bookmakers
        )
        
        # Run arbitrage calculation
        calculator = ArbitrageCalculator()
        arb_results = calculator.calculate_arbitrage([match])
        
        # Get the best odds across all bookmakers
        best_home_odds = max([b.markets[0]['outcomes'][0]['price'] for b in bookmakers])
        best_draw_odds = max([b.markets[0]['outcomes'][1]['price'] for b in bookmakers])
        best_away_odds = max([b.markets[0]['outcomes'][2]['price'] for b in bookmakers])
        
        # Calculate if there's an arbitrage opportunity
        sum_reciprocals = (1/best_home_odds) + (1/best_draw_odds) + (1/best_away_odds)
        
        # Occasionally create arbitrage opportunities based on team combination
        is_arbitrage = False
        if sum_reciprocals < 1.0:
            is_arbitrage = True
        # Inject some artificial arbitrage scenarios (roughly 15% of matches)
        elif (hash(f"{home_team}{away_team}{match_date.day}") % 100) < 15:
            # Force an arbitrage opportunity by adjusting the best odds slightly
            adjustment_factor = 1.05  # Scale best odds to create arbitrage
            best_home_odds = round(best_home_odds * adjustment_factor, 2)
            best_draw_odds = round(best_draw_odds * adjustment_factor, 2)
            best_away_odds = round(best_away_odds * adjustment_factor, 2)
            
            # Recalculate with new odds
            sum_reciprocals = (1/best_home_odds) + (1/best_draw_odds) + (1/best_away_odds)
            is_arbitrage = sum_reciprocals < 1.0
            
        profit = ((1.0 / sum_reciprocals) - 1.0) * 100 if is_arbitrage else 0
        
        # Calculate optimal stakes if there's an arbitrage opportunity
        home_stake = ((1/best_home_odds) / sum_reciprocals) * 100 if is_arbitrage else 0
        draw_stake = ((1/best_draw_odds) / sum_reciprocals) * 100 if is_arbitrage else 0
        away_stake = ((1/best_away_odds) / sum_reciprocals) * 100 if is_arbitrage else 0
        
        # Construct response
        return jsonify({
            "success": True,
            "data": {
                "type": "future" if match_date > current_date else "past",
                "homeTeam": home_team,
                "awayTeam": away_team,
                "matchDate": match_date.isoformat(),
                "prediction": {
                    "homeWinProbability": home_win_prob,
                    "drawProbability": draw_prob,
                    "awayWinProbability": away_win_prob,
                    "predictedWinner": home_team if home_win_prob > away_win_prob else away_team
                },
                "odds": {
                    "homeWin": best_home_odds,
                    "draw": best_draw_odds,
                    "awayWin": best_away_odds
                },
                "arbitrage": {
                    "isArbitrage": is_arbitrage,
                    "profit": round(profit, 2),
                    "homeStake": round(home_stake, 2),
                    "drawStake": round(draw_stake, 2),
                    "awayStake": round(away_stake, 2)
                }
            }
        })
    
    except Exception as e:
        logger.error(f"Error analyzing match: {str(e)}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    """
    Serve the frontend React app
    """
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__":
    # Get port from environment variable or use default
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True) 