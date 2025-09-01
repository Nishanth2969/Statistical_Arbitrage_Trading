# Football Arbitrage Betting Optimizer Frontend

This is the frontend application for the Football Arbitrage Betting Optimizer. It provides an intuitive interface for analyzing football matches, detecting arbitrage opportunities, and viewing predicted vs. actual results.

## Features

- Match analysis for past and future football/soccer matches
- Arbitrage opportunity detection and betting strategy recommendations
- Visualized probability and odds data
- Responsive design for mobile and desktop

## Technologies Used

- React 18
- Material-UI (MUI) for UI components
- React Router for navigation
- Axios for API requests
- date-fns for date handling

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm (v8 or higher)

### Installation

1. Clone the repository
2. Navigate to the frontend directory:
   ```
   cd frontend
   ```
3. Install dependencies:
   ```
   npm install
   ```
4. Start the development server:
   ```
   npm start
   ```
5. Open http://localhost:3000 in your browser

## Usage

1. Select home and away teams from the dropdown menus
2. Choose a match date
3. Click "Analyze Match" to see predictions and arbitrage opportunities
4. View match analysis and arbitrage recommendations

## API Integration

The frontend connects to the Python backend API. The API URL can be configured through environment variables:

```
REACT_APP_API_URL=http://localhost:5000
```

## Development

- Run tests:
  ```
  npm test
  ```
- Build for production:
  ```
  npm run build
  ```

## License

This project is licensed under the MIT License - see the LICENSE file for details. 