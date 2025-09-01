import React, { useState, useEffect } from 'react';
import { Box, Button, Card, CardContent, CircularProgress, Container, Divider, FormControl, Grid, InputLabel, MenuItem, Paper, Select, TextField, Typography, Alert, Chip } from '@mui/material';
import { useTheme } from '@mui/material/styles';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { LocalizationProvider, DatePicker } from '@mui/x-date-pickers';
import { getMatchAnalysis, getAvailableMatches } from '../services/api';
import MatchResultCard from './MatchResultCard';
import ArbitrageCard from './ArbitrageCard';
import { isValid, isFuture, isPast, subYears, addYears, format, parseISO } from 'date-fns';

// Popular football teams for dropdown
const POPULAR_TEAMS = [
  "Arsenal", "Real Madrid", "Barcelona", "Bayern Munich", "Manchester United", 
  "Liverpool", "Chelsea", "Juventus", "PSG", "Manchester City", "Inter Milan",
  "AC Milan", "Atletico Madrid", "Borussia Dortmund", "Tottenham", "Newcastle",
  "RB Leipzig", "Porto", "Benfica", "Ajax", "PSV", "Celtic", "Rangers"
];

const MatchAnalyzer = () => {
  const theme = useTheme();
  const [availableMatches, setAvailableMatches] = useState([]);
  const [selectedMatch, setSelectedMatch] = useState('');
  const [loading, setLoading] = useState(false);
  const [fetchingMatches, setFetchingMatches] = useState(true);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [dateError, setDateError] = useState('');

  // Fetch available matches on component mount
  useEffect(() => {
    const fetchMatches = async () => {
      try {
        setFetchingMatches(true);
        const response = await getAvailableMatches();
        if (response.success) {
          setAvailableMatches(response.data);
        } else {
          setError('Failed to load available matches');
        }
      } catch (err) {
        setError('Error loading available matches');
        console.error(err);
      } finally {
        setFetchingMatches(false);
      }
    };

    fetchMatches();
  }, []);

  const handleMatchChange = (e) => {
    setSelectedMatch(e.target.value);
  };

  const handleDateChange = (newDate) => {
    setDateError('');
    
    // Validate the date
    if (!newDate || !isValid(newDate)) {
      setDateError('Please select a valid date');
      return;
    }
    
    // Check if date is within 5 years of current date
    const now = new Date();
    const fiveYearsAgo = subYears(now, 5);
    const fiveYearsFromNow = addYears(now, 5);
    
    if (isPast(newDate) && newDate < fiveYearsAgo) {
      setDateError('Date is too far in the past. Please select a date within 5 years of today.');
      return;
    }
    
    if (isFuture(newDate) && newDate > fiveYearsFromNow) {
      setDateError('Date is too far in the future. Please select a date within 5 years of today.');
      return;
    }
    
    setSelectedMatch(newDate.toISOString().split('T')[0]);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    if (!selectedMatch) {
      setError('Please select a match');
      return;
    }
    
    // Find the selected match details
    const matchId = selectedMatch; // Now using the match ID directly
    const match = availableMatches.find(m => `${m.homeTeam}_${m.awayTeam}_${m.date}` === matchId);
    
    if (!match) {
      setError('Invalid match selection');
      return;
    }
    
    setLoading(true);
    try {
      const response = await getMatchAnalysis(
        match.homeTeam,
        match.awayTeam,
        match.date // Pass the exact date from our match data
      );
      
      if (response.success) {
        setResult(response.data);
      } else {
        setError(response.error || 'Failed to analyze match');
      }
    } catch (err) {
      setError('An error occurred while analyzing the match');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Format dates for display
  const formatMatchOption = (match) => {
    let formattedDate;
    try {
      // Parse and format the date to a readable format
      formattedDate = format(parseISO(match.date), 'MMMM d, yyyy');
    } catch (e) {
      formattedDate = match.date;
    }
    
    return (
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
        <span>{match.homeTeam} vs {match.awayTeam} - {formattedDate}</span>
        <Chip 
          label={match.type === 'past' ? 'Completed' : 'Upcoming'} 
          size="small"
          color={match.type === 'past' ? 'secondary' : 'primary'}
          sx={{ 
            ml: 1,
            fontSize: '0.7rem',
            height: '24px'
          }}
        />
      </Box>
    );
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Paper 
        elevation={3} 
        sx={{ 
          p: 3, 
          mb: 4, 
          borderRadius: 2,
          backgroundColor: theme.palette.background.paper
        }}
      >
        <Typography variant="h4" component="h1" gutterBottom align="center" 
          sx={{ color: theme.palette.primary.main, fontWeight: 'bold' }}>
          Football Match Analyzer
        </Typography>
        <Typography variant="body1" paragraph align="center" sx={{ mb: 3 }}>
          Analyze matches, check for arbitrage opportunities, and view predictions or past results
        </Typography>
        
        <Box component="form" onSubmit={handleSubmit} sx={{ mt: 3 }}>
          {fetchingMatches ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}>
              <CircularProgress />
            </Box>
          ) : (
            <>
              {availableMatches.length === 0 ? (
                <Alert severity="warning" sx={{ mb: 3 }}>
                  No matches available for analysis. Please try again later.
                </Alert>
              ) : (
                <Grid container spacing={3}>
                  <Grid item xs={12}>
                    <FormControl fullWidth>
                      <InputLabel id="match-select-label">Select Match</InputLabel>
                      <Select
                        labelId="match-select-label"
                        value={selectedMatch}
                        label="Select Match"
                        onChange={handleMatchChange}
                        renderValue={(selected) => {
                          const match = availableMatches.find(m => `${m.homeTeam}_${m.awayTeam}_${m.date}` === selected);
                          if (!match) return 'Select a match';
                          return `${match.homeTeam} vs ${match.awayTeam} - ${format(parseISO(match.date), 'MMM d, yyyy')}`;
                        }}
                      >
                        <MenuItem value="" disabled>
                          <em>Select a match</em>
                        </MenuItem>
                        
                        {/* Group matches by type */}
                        <MenuItem 
                          disabled 
                          sx={{ 
                            backgroundColor: theme.palette.background.default,
                            color: theme.palette.primary.main,
                            fontWeight: 'bold'
                          }}
                        >
                          Upcoming Matches
                        </MenuItem>
                        
                        {availableMatches
                          .filter(match => match.type === 'future')
                          .map((match, index) => (
                            <MenuItem 
                              key={`future-${index}`} 
                              value={`${match.homeTeam}_${match.awayTeam}_${match.date}`}
                            >
                              {formatMatchOption(match)}
                            </MenuItem>
                          ))
                        }
                        
                        <MenuItem 
                          disabled 
                          sx={{ 
                            backgroundColor: theme.palette.background.default,
                            color: theme.palette.secondary.main,
                            fontWeight: 'bold',
                            mt: 1
                          }}
                        >
                          Completed Matches
                        </MenuItem>
                        
                        {availableMatches
                          .filter(match => match.type === 'past')
                          .map((match, index) => (
                            <MenuItem 
                              key={`past-${index}`} 
                              value={`${match.homeTeam}_${match.awayTeam}_${match.date}`}
                            >
                              {formatMatchOption(match)}
                            </MenuItem>
                          ))
                        }
                      </Select>
                    </FormControl>
                  </Grid>
                  
                  <Grid item xs={12}>
                    <Button 
                      type="submit" 
                      variant="contained" 
                      color="primary" 
                      fullWidth
                      disabled={loading || !selectedMatch}
                      sx={{ 
                        py: 1.5, 
                        fontWeight: 'bold',
                        fontSize: '1.1rem'
                      }}
                    >
                      {loading ? <CircularProgress size={24} color="inherit" /> : 'Analyze Match'}
                    </Button>
                  </Grid>
                </Grid>
              )}
            </>
          )}
          
          {error && (
            <Typography color="error" align="center" sx={{ mt: 2 }}>
              {error}
            </Typography>
          )}
        </Box>
      </Paper>

      {result && (
        <Box sx={{ mt: 4 }}>
          <Grid container spacing={4}>
            <Grid item xs={12} md={6}>
              <MatchResultCard result={result} />
            </Grid>
            <Grid item xs={12} md={6}>
              <ArbitrageCard result={result} />
            </Grid>
          </Grid>
        </Box>
      )}
    </Container>
  );
};

export default MatchAnalyzer; 