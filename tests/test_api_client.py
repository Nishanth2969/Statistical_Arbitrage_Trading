import pytest
import json
from unittest.mock import patch, MagicMock
from src.api_client import OddsAPIClient, FootballAPIClient, APIError
from src.models import Match, Bookmaker
from tests.mock_data import MOCK_ODDS_API_RESPONSE, MOCK_FOOTBALL_API_RESPONSE
import requests


@pytest.fixture
def mock_odds_api_response():
    """Mock the odds API response."""
    return MOCK_ODDS_API_RESPONSE


@pytest.fixture
def mock_football_api_response():
    """Mock the football API response."""
    return MOCK_FOOTBALL_API_RESPONSE


@patch('src.api_client.ODDS_API_KEY', 'test_key')  # Mock the environment variable
@patch('src.api_client.LEAGUE', '')  # Override league filtering to include all matches in test
@patch('src.api_client.requests.get')
def test_odds_api_client_fetch_matches(mock_get, mock_odds_api_response):
    """Test fetching matches from OddsAPI."""
    # Mock the API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_odds_api_response
    mock_response.headers = {'x-requests-remaining': '100'}
    mock_get.return_value = mock_response
    
    # Create client and fetch matches
    client = OddsAPIClient()
    matches = client.fetch_matches()
    
    # Verify API request was made correctly
    mock_get.assert_called_once()
    
    # Verify response parsing
    assert len(matches) == 3
    assert isinstance(matches[0], Match)
    assert matches[0].home_team == "Manchester City"
    assert matches[0].away_team == "Real Madrid"
    
    # Check bookmakers
    assert len(matches[0].bookmakers) == 2
    assert isinstance(matches[0].bookmakers[0], Bookmaker)
    assert matches[0].bookmakers[0].key == "bet365"
    
    # Check for arbitrage match
    assert matches[2].id == "arb_match"
    assert matches[2].home_team == "Liverpool"
    assert matches[2].away_team == "PSG"


@patch('src.api_client.ODDS_API_KEY', 'test_key')  # Mock the environment variable
@patch('src.api_client.requests.get')
def test_odds_api_client_error_handling(mock_get):
    """Test error handling in OddsAPI client."""
    # Mock a requests exception
    mock_exception = requests.exceptions.RequestException("API error")
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_exception.response = mock_response
    mock_get.side_effect = mock_exception
    
    # Test error handling
    client = OddsAPIClient()
    with pytest.raises(APIError):
        client.fetch_matches()


@patch('src.api_client.FOOTBALL_API_KEY', 'test_key')  # Mock the environment variable
@patch('src.api_client.requests.get')
def test_football_api_client_fetch_fixtures(mock_get, mock_football_api_response):
    """Test fetching fixtures from FootballAPI."""
    # Mock the API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_football_api_response
    mock_get.return_value = mock_response
    
    # Create client and fetch fixtures
    client = FootballAPIClient()
    fixtures = client.fetch_fixtures()
    
    # Verify API request was made correctly
    mock_get.assert_called_once()
    
    # Verify fixtures data
    assert fixtures == mock_football_api_response
    assert len(fixtures["response"]) == 2
    assert fixtures["response"][0]["teams"]["home"]["name"] == "Manchester City"
    assert fixtures["response"][0]["teams"]["away"]["name"] == "Real Madrid" 