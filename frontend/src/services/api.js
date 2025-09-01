import axios from 'axios';

// Base URL for API
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001/api';

// Create axios instance
const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Mock data for past matches (actual results)
const PAST_MATCHES = {
  "Arsenal vs Real Madrid": { 
    date: "2023-11-01", 
    result: "2-1", 
    winner: "Arsenal",
    homeOdds: 2.40,
    drawOdds: 3.50,
    awayOdds: 3.20,
    arbitrage: true,
    profit: 2.02
  },
  "Manchester United vs Barcelona": { 
    date: "2023-10-15", 
    result: "1-1", 
    winner: "Draw",
    homeOdds: 2.70,
    drawOdds: 3.30,
    awayOdds: 2.80,
    arbitrage: false,
    profit: 0
  },
  "Liverpool vs Bayern Munich": { 
    date: "2023-12-12", 
    result: "0-3", 
    winner: "Bayern Munich",
    homeOdds: 2.10,
    drawOdds: 3.40,
    awayOdds: 3.50,
    arbitrage: true,
    profit: 1.42
  },
  "Chelsea vs Juventus": { 
    date: "2023-09-20", 
    result: "2-0", 
    winner: "Chelsea",
    homeOdds: 2.25,
    drawOdds: 3.10,
    awayOdds: 3.30,
    arbitrage: false,
    profit: 0
  },
  "PSG vs Manchester City": { 
    date: "2023-09-28", 
    result: "1-2", 
    winner: "Manchester City",
    homeOdds: 2.55,
    drawOdds: 3.40,
    awayOdds: 2.80,
    arbitrage: false,
    profit: 0
  }
};

// API Functions
export const getAvailableMatches = async () => {
  try {
    const response = await apiClient.get('/available-matches');
    return response.data;
  } catch (error) {
    console.error('Error fetching available matches:', error);
    
    // Fallback to mock data if the API call fails
    console.log('Falling back to mock data for available matches');
    
    // Get current date (without time component for accurate comparison)
    const today = new Date();
    today.setHours(0, 0, 0, 0); // Set to midnight for consistent comparison
    
    // Create mock data based on our existing PAST_MATCHES plus some future ones
    const pastMatches = Object.keys(PAST_MATCHES).map(key => {
      const teams = key.split(' vs ');
      const matchDate = new Date(PAST_MATCHES[key].date);
      return {
        homeTeam: teams[0],
        awayTeam: teams[1],
        date: PAST_MATCHES[key].date,
        type: matchDate < today ? 'past' : 'future'
      };
    });
    
    // Add additional past matches
    const additionalPastMatches = [
      { homeTeam: "Barcelona", awayTeam: "Bayern Munich", date: "2023-10-04" },
      { homeTeam: "Inter Milan", awayTeam: "Borussia Dortmund", date: "2023-10-24" },
      { homeTeam: "Napoli", awayTeam: "Real Madrid", date: "2023-10-03" },
      { homeTeam: "AC Milan", awayTeam: "PSG", date: "2023-11-07" },
      { homeTeam: "Atletico Madrid", awayTeam: "Lazio", date: "2023-12-13" },
      { homeTeam: "Benfica", awayTeam: "Red Bull Salzburg", date: "2023-09-20" },
      { homeTeam: "Celtic", awayTeam: "Feyenoord", date: "2023-11-28" },
      { homeTeam: "Liverpool", awayTeam: "Real Madrid", date: "2024-02-21" },
      { homeTeam: "Manchester City", awayTeam: "Inter Milan", date: "2024-02-07" },
      { homeTeam: "Porto", awayTeam: "Arsenal", date: "2024-02-21" },
      { homeTeam: "PSG", awayTeam: "Real Sociedad", date: "2024-02-14" },
      { homeTeam: "Napoli", awayTeam: "Barcelona", date: "2024-02-21" },
      { homeTeam: "PSV", awayTeam: "Borussia Dortmund", date: "2024-02-20" }
    ].map(match => {
      const matchDate = new Date(match.date);
      return {
        ...match,
        type: matchDate < today ? 'past' : 'future'
      };
    });
    
    // Add future matches (current season)
    const futureMatches = [
      { homeTeam: "Liverpool", awayTeam: "PSG", date: "2025-03-11" },
      { homeTeam: "Real Madrid", awayTeam: "Manchester City", date: "2025-02-19" },
      { homeTeam: "Bayern Munich", awayTeam: "Barcelona", date: "2025-03-05" },
      { homeTeam: "Juventus", awayTeam: "Arsenal", date: "2025-03-12" },
      { homeTeam: "Manchester United", awayTeam: "Atletico Madrid", date: "2025-02-27" },
      { homeTeam: "Chelsea", awayTeam: "Borussia Dortmund", date: "2025-04-02" },
      { homeTeam: "Tottenham", awayTeam: "Inter Milan", date: "2025-03-19" },
      { homeTeam: "Newcastle", awayTeam: "Ajax", date: "2025-04-09" },
      { homeTeam: "RB Leipzig", awayTeam: "Porto", date: "2025-03-26" },
      { homeTeam: "PSG", awayTeam: "Benfica", date: "2025-04-16" },
      { homeTeam: "Rangers", awayTeam: "Celtic", date: "2025-05-01" },
      { homeTeam: "Arsenal", awayTeam: "Bayern Munich", date: "2025-04-03" },
      { homeTeam: "Barcelona", awayTeam: "Manchester City", date: "2025-04-10" },
      { homeTeam: "Atletico Madrid", awayTeam: "Juventus", date: "2025-04-17" },
      { homeTeam: "Borussia Dortmund", awayTeam: "Liverpool", date: "2025-03-13" },
      { homeTeam: "Real Madrid", awayTeam: "Inter Milan", date: "2025-03-06" },
      { homeTeam: "AC Milan", awayTeam: "Barcelona", date: "2025-03-20" },
      { homeTeam: "Napoli", awayTeam: "Bayern Munich", date: "2025-04-24" },
      { homeTeam: "PSG", awayTeam: "Chelsea", date: "2025-05-08" },
      { homeTeam: "Manchester United", awayTeam: "Real Madrid", date: "2025-05-15" }
    ].map(match => {
      const matchDate = new Date(match.date);
      return {
        ...match,
        type: matchDate < today ? 'past' : 'future'
      };
    });
    
    // Combine and sort by date (most recent first)
    const allMatches = [...pastMatches, ...additionalPastMatches, ...futureMatches].sort((a, b) => 
      new Date(b.date) - new Date(a.date)
    );
    
    return {
      success: true,
      data: allMatches
    };
  }
};

export const getMatchAnalysis = async (homeTeam, awayTeam, matchDate) => {
  try {
    // Format the date properly before sending to the API
    // Convert to YYYY-MM-DD format without time to avoid parsing issues
    let formattedDate;
    if (matchDate instanceof Date && !isNaN(matchDate)) {
      // If it's a valid Date object, format it to YYYY-MM-DD
      formattedDate = matchDate.toISOString().split('T')[0];
    } else {
      // Handle string dates or other formats
      const dateObj = new Date(matchDate);
      if (!isNaN(dateObj.getTime())) {
        formattedDate = dateObj.toISOString().split('T')[0];
      } else {
        // If we can't parse it, just pass it as is and let the backend handle it
        formattedDate = matchDate;
      }
    }

    // Make a real API call to our Flask backend with the formatted date
    const response = await apiClient.post('/match-analysis', { 
      homeTeam, 
      awayTeam, 
      matchDate: formattedDate 
    });
    
    return response.data;
  } catch (error) {
    console.error('Error in getMatchAnalysis:', error);
    
    // Display the actual error instead of fallback if it's available
    if (error.response && error.response.data && error.response.data.error) {
      return {
        success: false,
        error: error.response.data.error
      };
    }
    
    // Fallback to mock data if the API call fails
    console.log('Falling back to mock data due to API error');
    
    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    const matchKey = `${homeTeam} vs ${awayTeam}`;
    const isFutureMatch = new Date(matchDate) > new Date();
    
    // For past matches, check if we have actual results
    if (!isFutureMatch && PAST_MATCHES[matchKey]) {
      return {
        success: true,
        data: {
          type: 'past',
          homeTeam,
          awayTeam,
          matchDate,
          prediction: {
            homeWinProbability: Math.round((1 / PAST_MATCHES[matchKey].homeOdds) * 100),
            drawProbability: Math.round((1 / PAST_MATCHES[matchKey].drawOdds) * 100),
            awayWinProbability: Math.round((1 / PAST_MATCHES[matchKey].awayOdds) * 100),
            predictedWinner: PAST_MATCHES[matchKey].homeOdds < PAST_MATCHES[matchKey].awayOdds ? homeTeam : awayTeam
          },
          actualResult: {
            score: PAST_MATCHES[matchKey].result,
            winner: PAST_MATCHES[matchKey].winner
          },
          odds: {
            homeWin: PAST_MATCHES[matchKey].homeOdds,
            draw: PAST_MATCHES[matchKey].drawOdds,
            awayWin: PAST_MATCHES[matchKey].awayOdds,
          },
          arbitrage: {
            isArbitrage: PAST_MATCHES[matchKey].arbitrage,
            profit: PAST_MATCHES[matchKey].profit,
            homeStake: PAST_MATCHES[matchKey].arbitrage ? 40 + Math.random() * 10 : 0,
            drawStake: PAST_MATCHES[matchKey].arbitrage ? 25 + Math.random() * 10 : 0, 
            awayStake: PAST_MATCHES[matchKey].arbitrage ? 25 + Math.random() * 10 : 0
          }
        }
      };
    } 
    
    // For other matches, generate simulated prediction data
    const homeWinProb = 30 + Math.floor(Math.random() * 40);
    const drawProb = 20 + Math.floor(Math.random() * 20);
    const awayWinProb = 100 - homeWinProb - drawProb;
    
    const homeOdds = (1 / (homeWinProb / 100)) * (0.95 + Math.random() * 0.05);
    const drawOdds = (1 / (drawProb / 100)) * (0.95 + Math.random() * 0.05);
    const awayOdds = (1 / (awayWinProb / 100)) * (0.95 + Math.random() * 0.05);
    
    const sumReciprocals = (1/homeOdds) + (1/drawOdds) + (1/awayOdds);
    const isArbitrage = sumReciprocals < 1.0;
    const profit = isArbitrage ? ((1.0 / sumReciprocals) - 1.0) * 100 : 0;
    
    const homeStake = isArbitrage ? ((1/homeOdds) / sumReciprocals) * 100 : 0;
    const drawStake = isArbitrage ? ((1/drawOdds) / sumReciprocals) * 100 : 0;
    const awayStake = isArbitrage ? ((1/awayOdds) / sumReciprocals) * 100 : 0;
    
    return {
      success: true,
      data: {
        type: isFutureMatch ? 'future' : 'past',
        homeTeam,
        awayTeam,
        matchDate,
        prediction: {
          homeWinProbability: homeWinProb,
          drawProbability: drawProb,
          awayWinProbability: awayWinProb,
          predictedWinner: homeWinProb > awayWinProb ? homeTeam : awayTeam
        },
        odds: {
          homeWin: parseFloat(homeOdds.toFixed(2)),
          draw: parseFloat(drawOdds.toFixed(2)),
          awayWin: parseFloat(awayOdds.toFixed(2)),
        },
        arbitrage: {
          isArbitrage,
          profit: parseFloat(profit.toFixed(2)),
          homeStake: parseFloat(homeStake.toFixed(2)),
          drawStake: parseFloat(drawStake.toFixed(2)),
          awayStake: parseFloat(awayStake.toFixed(2))
        }
      }
    };
  }
}; 