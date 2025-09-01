class Bookmaker:
    """Class representing a bookmaker with their odds."""
    
    def __init__(self, key, title, last_update, markets):
        self.key = key
        self.title = title
        self.last_update = last_update
        self.markets = markets


class Match:
    """Class representing a football match with bookmaker odds."""
    
    def __init__(self, id, sport_key, sport_title, commence_time, home_team, away_team, bookmakers):
        self.id = id
        self.sport_key = sport_key
        self.sport_title = sport_title
        self.commence_time = commence_time
        self.home_team = home_team
        self.away_team = away_team
        self.bookmakers = bookmakers 