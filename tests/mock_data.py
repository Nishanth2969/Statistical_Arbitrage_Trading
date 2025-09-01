from datetime import datetime, timedelta

# Mock data for odds API response
MOCK_ODDS_API_RESPONSE = [
    {
        "id": "match1",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": (datetime.now() + timedelta(days=1)).isoformat(),
        "home_team": "Manchester City",
        "away_team": "Real Madrid",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Manchester City", "price": 2.1},
                            {"name": "Real Madrid", "price": 3.5},
                            {"name": "Draw", "price": 3.4}
                        ]
                    }
                ]
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Manchester City", "price": 2.0},
                            {"name": "Real Madrid", "price": 3.6},
                            {"name": "Draw", "price": 3.5}
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "match2",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": (datetime.now() + timedelta(days=1)).isoformat(),
        "home_team": "Bayern Munich",
        "away_team": "Barcelona",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Bayern Munich", "price": 2.4},
                            {"name": "Barcelona", "price": 2.9},
                            {"name": "Draw", "price": 3.6}
                        ]
                    }
                ]
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Bayern Munich", "price": 2.3},
                            {"name": "Barcelona", "price": 3.0},
                            {"name": "Draw", "price": 3.5}
                        ]
                    }
                ]
            }
        ]
    },
    # Arbitrage opportunity mock data
    # Odds where 1/h + 1/d + 1/a < 1
    # 1/3.2 + 1/4.5 + 1/5.0 = 0.3125 + 0.2222 + 0.2 = 0.7347 < 1
    {
        "id": "arb_match",
        "sport_key": "soccer_uefa_champs_league",
        "sport_title": "UEFA Champions League",
        "commence_time": (datetime.now() + timedelta(days=2)).isoformat(),
        "home_team": "Liverpool",
        "away_team": "PSG",
        "bookmakers": [
            {
                "key": "bet365",
                "title": "Bet365",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Liverpool", "price": 3.2},
                            {"name": "PSG", "price": 4.8},
                            {"name": "Draw", "price": 4.0}
                        ]
                    }
                ]
            },
            {
                "key": "unibet",
                "title": "Unibet",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Liverpool", "price": 3.0},
                            {"name": "PSG", "price": 5.0},
                            {"name": "Draw", "price": 4.1}
                        ]
                    }
                ]
            },
            {
                "key": "williamhill",
                "title": "William Hill",
                "last_update": datetime.now().isoformat(),
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Liverpool", "price": 3.1},
                            {"name": "PSG", "price": 4.9},
                            {"name": "Draw", "price": 4.5}
                        ]
                    }
                ]
            }
        ]
    }
]

# Mock data for football API response
MOCK_FOOTBALL_API_RESPONSE = {
    "response": [
        {
            "fixture": {
                "id": 123456,
                "date": (datetime.now() + timedelta(days=1)).isoformat(),
                "status": {"short": "NS", "long": "Not Started"}
            },
            "league": {
                "id": 2,
                "name": "UEFA Champions League",
                "country": "World",
                "logo": "https://media.api-sports.io/football/leagues/2.png",
                "season": 2023
            },
            "teams": {
                "home": {
                    "id": 50,
                    "name": "Manchester City",
                    "logo": "https://media.api-sports.io/football/teams/50.png"
                },
                "away": {
                    "id": 541,
                    "name": "Real Madrid",
                    "logo": "https://media.api-sports.io/football/teams/541.png"
                }
            }
        },
        {
            "fixture": {
                "id": 123457,
                "date": (datetime.now() + timedelta(days=1)).isoformat(),
                "status": {"short": "NS", "long": "Not Started"}
            },
            "league": {
                "id": 2,
                "name": "UEFA Champions League",
                "country": "World",
                "logo": "https://media.api-sports.io/football/leagues/2.png",
                "season": 2023
            },
            "teams": {
                "home": {
                    "id": 157,
                    "name": "Bayern Munich",
                    "logo": "https://media.api-sports.io/football/teams/157.png"
                },
                "away": {
                    "id": 529,
                    "name": "Barcelona",
                    "logo": "https://media.api-sports.io/football/teams/529.png"
                }
            }
        }
    ]
} 