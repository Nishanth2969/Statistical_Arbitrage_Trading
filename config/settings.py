import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
ODDS_API_KEY = os.getenv("ODDS_API_KEY")
FOOTBALL_API_KEY = os.getenv("FOOTBALL_API_KEY")

# API Endpoints
ODDS_API_BASE_URL = "https://api.the-odds-api.com/v4"
FOOTBALL_API_BASE_URL = "https://api-football-v1.p.rapidapi.com/v3"

# Betting Parameters
TOTAL_STAKE = 100  # Total amount to stake in dollars
MIN_ARBITRAGE_THRESHOLD = 0.98  # Arbitrage exists when sum of inverse odds is below this value
# Lower this value to find more arbitrage opportunities (0.97-0.99 is typical)

# Target Bookmakers (empty list means all available)
TARGET_BOOKMAKERS = [
    "bet365", 
    "unibet", 
    "betfair", 
    "paddypower", 
    "williamhill", 
    "skybet", 
    "ladbrokes", 
    "coral"
]

# Sport and League Configuration
SPORT = "football"
LEAGUE = ""  # Empty to get all football matches, then filter by title
CHAMPIONS_LEAGUE_KEYWORDS = [
    "champions league",
    "uefa champions",
    "ucl"
]
CHAMPIONS_LEAGUE_ONLY = False  # Set to True to only show Champions League matches

# Request Parameters
ODDS_MARKETS = ["h2h"]  # h2h = Home, Draw, Away
REGIONS = ["eu", "uk", "us"]  # regions for odds format (eu=decimal, uk=fractional, us=american)

# Application Settings
REQUEST_TIMEOUT = 10  # seconds
REQUEST_DELAY = 1  # seconds between API calls to avoid rate limiting
CACHE_EXPIRY = 300  # seconds to cache data before refreshing 
SHOW_ALL_MATCHES = False  # Set to True to show all matches, not just arbitrage opportunities 