import requests
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from config.settings import (
    ODDS_API_KEY, FOOTBALL_API_KEY, ODDS_API_BASE_URL, 
    FOOTBALL_API_BASE_URL, SPORT, LEAGUE, ODDS_MARKETS, REGIONS,
    REQUEST_TIMEOUT, REQUEST_DELAY, CHAMPIONS_LEAGUE_KEYWORDS,
    CHAMPIONS_LEAGUE_ONLY
)
from src.models import Match, Bookmaker, APIError

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OddsAPIClient:
    """Client for fetching odds data from The Odds API."""
    
    def __init__(self):
        self.api_key = ODDS_API_KEY
        self.base_url = ODDS_API_BASE_URL
        if not self.api_key:
            raise ValueError("ODDS_API_KEY not found in environment variables")
    
    def fetch_matches(self, sport: str = SPORT, regions: List[str] = REGIONS, 
                     markets: List[str] = ODDS_MARKETS) -> List[Match]:
        """
        Fetch upcoming matches with odds from The Odds API.
        
        Args:
            sport: Sport key (e.g., "football" or "soccer")
            regions: List of regions for odds format
            markets: List of market types to fetch
            
        Returns:
            List of Match objects with bookmaker odds
        """
        # Some APIs use "soccer" instead of "football", try both if needed
        sports_to_try = [sport]
        if sport == "football":
            sports_to_try.append("soccer")
        
        all_matches = []
        
        for current_sport in sports_to_try:
            url = f"{self.base_url}/sports/{current_sport}/odds"
            params = {
                "apiKey": self.api_key,
                "regions": ",".join(regions),
                "markets": ",".join(markets),
            }
            
            logger.info(f"Fetching matches for {current_sport} from The Odds API")
            
            try:
                response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()
                
                # Respect rate limiting
                remaining = int(response.headers.get('x-requests-remaining', 0))
                logger.info(f"API requests remaining: {remaining}")
                time.sleep(REQUEST_DELAY)
                
                raw_matches = response.json()
                logger.info(f"Received {len(raw_matches)} matches from API for {current_sport}")
                
                all_matches.extend(raw_matches)
                
            except requests.exceptions.RequestException as e:
                status_code = e.response.status_code if hasattr(e, 'response') else None
                error_msg = f"Error fetching {current_sport} matches: {str(e)}"
                logger.error(error_msg)
                # Only raise if this is the last sport to try
                if current_sport == sports_to_try[-1] and not all_matches:
                    raise APIError(error_msg, status_code)
        
        logger.info(f"Total matches fetched: {len(all_matches)}")
        return self._parse_matches(all_matches)
    
    def _is_champions_league_match(self, match_data: Dict[str, Any]) -> bool:
        """
        Check if a match is a Champions League match based on keywords.
        
        Args:
            match_data: Match data from API
            
        Returns:
            True if the match is a Champions League match
        """
        sport_key = match_data.get("sport_key", "").lower()
        sport_title = match_data.get("sport_title", "").lower()
        
        # Check for Champions League keywords in title or key
        for keyword in CHAMPIONS_LEAGUE_KEYWORDS:
            if keyword in sport_key or keyword in sport_title:
                return True
                
        # Check team names for major Champions League teams
        champions_league_teams = [
            "real madrid", "barcelona", "bayern", "liverpool", 
            "manchester city", "manchester utd", "manchester united", "man city", "man utd",
            "psg", "paris", "juventus", "juve", "chelsea", "arsenal", 
            "atletico", "atlético", "milan", "inter", "napoli", "leipzig",
            "dortmund", "porto", "benfica", "ajax", "sporting", "salzburg",
            "shakhtar", "dynamo", "celtic", "monaco", "leverkusen", "villarreal",
            "sevilla", "atalanta", "roma", "lazio", "lyon", "marseille",
            "club brugge", "galatasaray", "psv", "feyenoord", "crvena zvezda", "red star"
        ]
        
        home_team = match_data.get("home_team", "").lower()
        away_team = match_data.get("away_team", "").lower()
        
        for team in champions_league_teams:
            if team in home_team or team in away_team:
                return True
                
        return False
    
    def _parse_matches(self, data: List[Dict[str, Any]]) -> List[Match]:
        """Parse raw API response into Match objects."""
        matches = []
        cl_matches = 0
        
        # First check if we can identify any Champions League matches
        identified_cl_matches = any(self._is_champions_league_match(match_data) for match_data in data)
        
        # If Champions League only mode is enabled but no matches were found,
        # temporarily disable the filter to include some matches
        temporary_disable_cl_filter = CHAMPIONS_LEAGUE_ONLY and not identified_cl_matches
        if temporary_disable_cl_filter:
            logger.warning("No Champions League matches identified, showing all matches instead")
        
        for match_data in data:
            # Filter for Champions League matches if specified (unless temp disabled)
            is_cl_match = self._is_champions_league_match(match_data)
            if CHAMPIONS_LEAGUE_ONLY and not is_cl_match and not temporary_disable_cl_filter:
                continue
                
            # Filter by LEAGUE if specified
            if LEAGUE and LEAGUE not in match_data.get("sport_key", "").lower():
                continue
                
            bookmakers = []
            for bookie in match_data.get("bookmakers", []):
                markets = {}
                for market in bookie.get("markets", []):
                    if market["key"] == "h2h":
                        # Typically: 0 = home, 1 = away, 2 = draw (check API docs)
                        for outcome in market.get("outcomes", []):
                            if outcome["name"] == match_data.get("home_team"):
                                markets["h"] = outcome["price"]
                            elif outcome["name"] == match_data.get("away_team"):
                                markets["a"] = outcome["price"]
                            else:
                                markets["d"] = outcome["price"]
                
                bookmaker = Bookmaker(
                    key=bookie["key"],
                    title=bookie["title"],
                    last_update=datetime.fromisoformat(bookie["last_update"]),
                    markets=markets
                )
                bookmakers.append(bookmaker)
            
            # Skip matches with no bookmakers
            if not bookmakers:
                continue
                
            # Create Match object
            match = Match(
                id=match_data["id"],
                sport_key=match_data["sport_key"],
                sport_title=match_data["sport_title"],
                commence_time=datetime.fromisoformat(match_data["commence_time"]),
                home_team=match_data["home_team"],
                away_team=match_data["away_team"],
                bookmakers=bookmakers
            )
            
            if is_cl_match:
                cl_matches += 1
                
            matches.append(match)
        
        logger.info(f"Filtered to {len(matches)} relevant matches ({cl_matches} Champions League matches)")
        return matches


class FootballAPIClient:
    """Client for fetching additional football data from API-Football."""
    
    def __init__(self):
        self.api_key = FOOTBALL_API_KEY
        self.base_url = FOOTBALL_API_BASE_URL
        if not self.api_key:
            logger.warning("FOOTBALL_API_KEY not found in environment variables")
    
    def fetch_fixtures(self, league_id: int = 2) -> Dict[str, Any]:
        """
        Fetch upcoming Champions League fixtures.
        League ID 2 is Champions League in API-Football.
        
        Returns:
            Dictionary of fixture data
        """
        if not self.api_key:
            logger.warning("Skipping API-Football request due to missing API key")
            return {}
            
        url = f"{self.base_url}/fixtures"
        headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": "api-football-v1.p.rapidapi.com"
        }
        params = {
            "league": league_id,
            "season": self._get_current_season(),
            "next": 10  # Get next 10 matches
        }
        
        logger.info(f"Fetching Champions League fixtures from API-Football")
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # Respect rate limiting
            time.sleep(REQUEST_DELAY)
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            status_code = e.response.status_code if hasattr(e, 'response') else None
            error_msg = f"Error fetching fixtures: {str(e)}"
            logger.error(error_msg)
            # We don't raise here as this API is supplementary
            return {}
    
    def _get_current_season(self) -> int:
        """
        Calculate the current Champions League season based on current date.
        Champions League typically runs from September to May.
        
        Returns:
            Current season year (the starting year of the season)
        """
        now = datetime.now()
        if now.month >= 6:  # June or later
            return now.year
        else:
            return now.year - 1 