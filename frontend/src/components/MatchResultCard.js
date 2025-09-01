import React from 'react';
import { Box, Card, CardContent, Chip, Divider, Grid, Typography } from '@mui/material';
import { useTheme } from '@mui/material/styles';
import SportsSoccerIcon from '@mui/icons-material/SportsSoccer';
import EmojiEventsIcon from '@mui/icons-material/EmojiEvents';
import CalendarTodayIcon from '@mui/icons-material/CalendarToday';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import PredictionIcon from '@mui/icons-material/Psychology';
import { format } from 'date-fns';

// Professional color palette
const colors = {
  primary: '#1e3a8a', // Deep blue
  secondary: '#164e63', // Dark teal
  background: '#f8fafc', // Light gray-blue
  cardBg: '#ffffff',
  success: '#047857', // Forest green
  warning: '#ca8a04', // Gold
  lightBorder: '#e2e8f0',
  text: {
    primary: '#1e293b', // Dark slate
    secondary: '#64748b', // Medium slate
    light: '#94a3b8' // Light slate
  },
  hover: {
    primary: '#1e40af', // Slightly lighter blue
    shadow: 'rgba(15, 23, 42, 0.1)' // Subtle shadow
  }
};

const MatchResultCard = ({ result }) => {
  const theme = useTheme();
  
  // Add safety checks in case result is not fully formed
  if (!result) {
    return (
      <Card elevation={2} sx={{ backgroundColor: colors.cardBg, borderRadius: 2 }}>
        <CardContent>
          <Typography color={colors.text.secondary}>Loading match data...</Typography>
        </CardContent>
      </Card>
    );
  }
  
  const isPastMatch = result.type === 'past';
  const matchDate = new Date(result.matchDate);
  
  // Format date for display
  const formattedDate = format(matchDate, 'MMMM d, yyyy');
  
  // Determine predicted winner color with null checks
  const getWinnerColor = (team) => {
    if (isPastMatch && result.actualResult && result.actualResult.winner === team) {
      return colors.success;
    }
    if (result.prediction && result.prediction.predictedWinner === team) {
      return colors.primary;
    }
    return colors.text.primary;
  };

  return (
    <Card 
      elevation={2} 
      sx={{ 
        height: '100%', 
        borderRadius: 2,
        backgroundColor: colors.cardBg,
        border: `1px solid ${colors.lightBorder}`,
        transition: 'all 0.3s ease',
        '&:hover': {
          transform: 'translateY(-5px)',
          boxShadow: `0 10px 20px ${colors.hover.shadow}`
        }
      }}
    >
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <SportsSoccerIcon sx={{ mr: 1, color: colors.primary }} />
          <Typography variant="h5" component="h2" sx={{ fontWeight: 600, color: colors.primary }}>
            Match Analysis
          </Typography>
        </Box>
        
        <Divider sx={{ mb: 2, backgroundColor: colors.lightBorder }} />
        
        <Box sx={{ mb: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <CalendarTodayIcon fontSize="small" sx={{ mr: 1, color: colors.text.light }} />
            <Typography variant="body2" color={colors.text.secondary}>
              {formattedDate}
            </Typography>
          </Box>
          
          <Typography 
            variant="h6" 
            align="center" 
            gutterBottom 
            sx={{ 
              fontWeight: 600, 
              mt: 2, 
              pb: 2, 
              borderBottom: `1px solid ${colors.lightBorder}`,
              color: colors.text.primary
            }}
          >
            {result.homeTeam} vs {result.awayTeam}
          </Typography>
          
          {isPastMatch && result.actualResult && (
            <Box sx={{ mt: 2, mb: 3, textAlign: 'center' }}>
              <Chip 
                icon={<EmojiEventsIcon />} 
                label={`Actual Result: ${result.actualResult.score}`} 
                sx={{ 
                  mb: 1, 
                  backgroundColor: colors.secondary,
                  color: '#ffffff',
                  fontWeight: 500,
                  '& .MuiChip-icon': { color: '#ffffff' }
                }}
              />
              <Typography variant="body1" sx={{ fontWeight: 600, color: colors.success }}>
                Winner: {result.actualResult.winner}
              </Typography>
            </Box>
          )}
        </Box>
        
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom sx={{ 
            display: 'flex', 
            alignItems: 'center',
            color: colors.text.primary,
            fontWeight: 600
          }}>
            <PredictionIcon sx={{ mr: 1, color: colors.secondary }} />
            Prediction
          </Typography>
          
          {result.prediction && (
            <Grid container spacing={2} sx={{ mt: 1 }}>
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background,
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Home Win</Typography>
                  <Typography 
                    variant="h6" 
                    sx={{ 
                      fontWeight: 600, 
                      color: getWinnerColor(result.homeTeam)
                    }}
                  >
                    {result.prediction.homeWinProbability}%
                  </Typography>
                </Box>
              </Grid>
              
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background,
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Draw</Typography>
                  <Typography 
                    variant="h6" 
                    sx={{ 
                      fontWeight: 600,
                      color: isPastMatch && result.actualResult && result.actualResult.winner === 'Draw' 
                        ? colors.success
                        : colors.text.primary
                    }}
                  >
                    {result.prediction.drawProbability}%
                  </Typography>
                </Box>
              </Grid>
              
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background,
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Away Win</Typography>
                  <Typography 
                    variant="h6" 
                    sx={{ 
                      fontWeight: 600,
                      color: getWinnerColor(result.awayTeam)
                    }}
                  >
                    {result.prediction.awayWinProbability}%
                  </Typography>
                </Box>
              </Grid>
            </Grid>
          )}
          
          {result.prediction && (
            <Box sx={{ mt: 2, textAlign: 'center' }}>
              <Chip 
                icon={<CheckCircleIcon />} 
                label={`Predicted Winner: ${result.prediction.predictedWinner}`} 
                sx={{ 
                  fontWeight: 600,
                  backgroundColor: isPastMatch ? 'transparent' : colors.primary,
                  color: isPastMatch ? colors.primary : '#ffffff',
                  border: isPastMatch ? `1px solid ${colors.primary}` : 'none',
                  '& .MuiChip-icon': { 
                    color: isPastMatch ? colors.primary : '#ffffff'
                  }
                }}
              />
            </Box>
          )}
        </Box>
        
        {result.odds && (
          <Box sx={{ mt: 3 }}>
            <Typography variant="h6" gutterBottom sx={{ color: colors.text.primary, fontWeight: 600 }}>Bookmaker Odds</Typography>
            <Grid container spacing={2}>
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background, 
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Home</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600, color: colors.text.primary }}>
                    {result.odds.homeWin.toFixed(2)}
                  </Typography>
                </Box>
              </Grid>
              
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background, 
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Draw</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600, color: colors.text.primary }}>
                    {result.odds.draw.toFixed(2)}
                  </Typography>
                </Box>
              </Grid>
              
              <Grid item xs={4}>
                <Box sx={{ 
                  textAlign: 'center', 
                  p: 1.5, 
                  backgroundColor: colors.background, 
                  borderRadius: 1,
                  border: `1px solid ${colors.lightBorder}`
                }}>
                  <Typography variant="body2" color={colors.text.secondary}>Away</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600, color: colors.text.primary }}>
                    {result.odds.awayWin.toFixed(2)}
                  </Typography>
                </Box>
              </Grid>
            </Grid>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default MatchResultCard; 