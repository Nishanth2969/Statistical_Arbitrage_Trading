# Champions League Arbitrage Betting Optimizer

A full-stack application for analyzing football matches, detecting arbitrage opportunities, and optimizing betting strategies. The application supports both general football matches and Champions League matches specifically.

## Features

- **Match Analysis**: Analyze past and future football matches
- **Arbitrage Betting**: Automatically detect and calculate arbitrage opportunities
- **Champions League Focus**: Special mode for Champions League matches
- **Betting Strategy**: Get detailed recommendations on optimal stake distribution
- **Historical Analysis**: Compare predictions against actual results for past matches
- **Modern UI**: Responsive and intuitive interface built with React and Material-UI

## Project Structure

```
CL-Arbitrage-Betting-Optimizer/
├── frontend/               # React frontend application
│   ├── public/             # Public assets
│   ├── src/                # React application source code
│   ├── package.json        # Frontend dependencies
│   └── README.md           # Frontend-specific documentation
├── src/                    # Python backend application
│   ├── api_client.py       # Client for betting odds API
│   ├── arbitrage_calculator.py # Core arbitrage detection logic
│   ├── match.py            # Match data models
│   ├── server.py           # Flask server for frontend integration
│   └── ...                 # Other backend modules
├── tests/                  # Test files
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Setup and Installation

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm 8 or higher

### Backend Setup

1. Create and activate a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   - Create a `.env` file in the root directory
   - Add your API key for The Odds API: `API_KEY=your_api_key_here`

4. Run the backend server:
   ```
   python -m src.server
   ```
   The server will start on http://localhost:5000

### Frontend Setup

1. Navigate to the frontend directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Start the development server:
   ```
   npm start
   ```
   The frontend will be available at http://localhost:3000

## Usage

1. Open the application in your web browser
2. Select home and away teams from the dropdown menus
3. Choose a match date
4. Click "Analyze Match" to see predictions and arbitrage opportunities
5. For past matches, you'll see both predicted and actual results
6. For future matches, you'll see predictions and potential arbitrage opportunities

## Running Tests

```
# Run backend tests
pytest

# Run frontend tests
cd frontend
npm test
```

## API Documentation

The backend exposes the following main endpoints:

- `POST /api/match-analysis`: Analyzes a match for arbitrage opportunities
  - Request body: `{ "homeTeam": "Team1", "awayTeam": "Team2", "matchDate": "2023-04-08" }`
  - Returns match analysis with odds, probabilities, and arbitrage information

## License

This project is licensed under the MIT License. 