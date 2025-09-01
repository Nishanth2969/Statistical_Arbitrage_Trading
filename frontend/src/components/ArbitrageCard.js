import React from 'react';
import { Box, Card, CardContent, Chip, Divider, Grid, Typography, LinearProgress, Alert, Tooltip } from '@mui/material';
import { useTheme } from '@mui/material/styles';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import MoneyOffIcon from '@mui/icons-material/MoneyOff';
import InfoIcon from '@mui/icons-material/Info';
import HelpIcon from '@mui/icons-material/Help';

// Professional color palette - matching MatchResultCard
const colors = {
  primary: '#1e3a8a', // Deep blue
  secondary: '#164e63', // Dark teal
  background: '#f8fafc', // Light gray-blue
  cardBg: '#ffffff',
  success: '#047857', // Forest green
  error: '#b91c1c', // Dark red
  warning: '#ca8a04', // Gold
  info: '#0891b2', // Teal
  lightBorder: '#e2e8f0',
  text: {
    primary: '#1e293b', // Dark slate
    secondary: '#64748b', // Medium slate
    light: '#94a3b8' // Light slate
  },
  hover: {
    primary: '#1e40af', // Slightly lighter blue
    shadow: 'rgba(15, 23, 42, 0.1)' // Subtle shadow
  },
  progressBar: {
    home: '#1e40af', // Blue
    draw: '#047857', // Green
    away: '#0891b2', // Teal
    bg: '#e2e8f0' // Light gray
  }
};

const ArbitrageCard = ({ result }) => {
  const theme = useTheme();
  const { arbitrage } = result;
  
  // Determine arbitrage opportunity status
  const hasArbitrageOpportunity = arbitrage.isArbitrage;
  
  // Calculate total stake
  const totalStake = arbitrage.homeStake + arbitrage.drawStake + arbitrage.awayStake;
  
  // Calculate stake percentages for display
  const homeStakePercent = hasArbitrageOpportunity ? (arbitrage.homeStake / totalStake) * 100 : 0;
  const drawStakePercent = hasArbitrageOpportunity ? (arbitrage.drawStake / totalStake) * 100 : 0;
  const awayStakePercent = hasArbitrageOpportunity ? (arbitrage.awayStake / totalStake) * 100 : 0;

  return (
    <Card 
      elevation={2} 
      sx={{ 
        height: '100%', 
        borderRadius: 2,
        backgroundColor: colors.cardBg,
        transition: 'all 0.3s ease',
        border: hasArbitrageOpportunity ? `2px solid ${colors.success}` : `1px solid ${colors.lightBorder}`,
        '&:hover': {
          transform: 'translateY(-5px)',
          boxShadow: `0 10px 20px ${colors.hover.shadow}`
        }
      }}
    >
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          {hasArbitrageOpportunity ? (
            <TrendingUpIcon sx={{ mr: 1, color: colors.success }} />
          ) : (
            <MoneyOffIcon sx={{ mr: 1, color: colors.error }} />
          )}
          <Typography variant="h5" component="h2" sx={{ fontWeight: 600, color: hasArbitrageOpportunity ? colors.success : colors.primary }}>
            Arbitrage Analysis
          </Typography>
          
          <Tooltip title="Arbitrage opportunities occur when the combined probabilities from different bookmakers allow for a guaranteed profit regardless of outcome." placement="top">
            <InfoIcon sx={{ ml: 1, color: colors.text.light, cursor: 'pointer' }} />
          </Tooltip>
        </Box>
        
        <Divider sx={{ mb: 2, backgroundColor: colors.lightBorder }} />
        
        {hasArbitrageOpportunity ? (
          <Alert 
            severity="success" 
            icon={<AccountBalanceIcon />}
            sx={{ 
              mb: 3, 
              alignItems: 'center', 
              '& .MuiAlert-message': { width: '100%' },
              backgroundColor: 'rgba(4, 120, 87, 0.08)',
              color: colors.success,
              '& .MuiAlert-icon': { color: colors.success } 
            }}
          >
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
              Arbitrage Opportunity Detected!
            </Typography>
            <Typography variant="body2">
              Guaranteed profit: <strong>{arbitrage.profit.toFixed(2)}%</strong> on total stake
            </Typography>
          </Alert>
        ) : (
          <Alert 
            severity="info" 
            icon={<HelpIcon />}
            sx={{ 
              mb: 3,
              backgroundColor: 'rgba(8, 145, 178, 0.08)',
              color: colors.info,
              '& .MuiAlert-icon': { color: colors.info }
            }}
          >
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
              No Arbitrage Opportunity
            </Typography>
            <Typography variant="body2">
              The current odds don't present an arbitrage opportunity.
            </Typography>
          </Alert>
        )}
        
        <Box sx={{ mb: 4 }}>
          <Typography variant="h6" gutterBottom sx={{ color: colors.text.primary, fontWeight: 600 }}>
            Betting Strategy
          </Typography>
          
          <Grid container spacing={2} sx={{ mb: 2 }}>
            <Grid item xs={12}>
              <Box sx={{ 
                p: 2.5, 
                backgroundColor: colors.background, 
                borderRadius: 2, 
                border: `1px solid ${colors.lightBorder}`
              }}>
                <Typography variant="subtitle2" gutterBottom sx={{ color: colors.text.primary, fontWeight: 600 }}>
                  Total Stake: 100 units
                </Typography>
                
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1.5 }}>
                  <Typography variant="body2" sx={{ width: '80px', color: colors.text.secondary }}>
                    Home Bet:
                  </Typography>
                  <Box sx={{ flexGrow: 1, ml: 1 }}>
                    <LinearProgress 
                      variant="determinate" 
                      value={homeStakePercent} 
                      sx={{ 
                        height: 10, 
                        borderRadius: 5,
                        backgroundColor: colors.progressBar.bg,
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: colors.progressBar.home
                        }
                      }} 
                    />
                  </Box>
                  <Typography variant="body2" sx={{ ml: 2, fontWeight: 600, minWidth: '70px', textAlign: 'right', color: colors.text.primary }}>
                    {hasArbitrageOpportunity ? arbitrage.homeStake.toFixed(2) : '0.00'} units
                  </Typography>
                </Box>
                
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1.5 }}>
                  <Typography variant="body2" sx={{ width: '80px', color: colors.text.secondary }}>
                    Draw Bet:
                  </Typography>
                  <Box sx={{ flexGrow: 1, ml: 1 }}>
                    <LinearProgress 
                      variant="determinate" 
                      value={drawStakePercent} 
                      sx={{ 
                        height: 10, 
                        borderRadius: 5,
                        backgroundColor: colors.progressBar.bg,
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: colors.progressBar.draw
                        }
                      }} 
                    />
                  </Box>
                  <Typography variant="body2" sx={{ ml: 2, fontWeight: 600, minWidth: '70px', textAlign: 'right', color: colors.text.primary }}>
                    {hasArbitrageOpportunity ? arbitrage.drawStake.toFixed(2) : '0.00'} units
                  </Typography>
                </Box>
                
                <Box sx={{ display: 'flex', alignItems: 'center' }}>
                  <Typography variant="body2" sx={{ width: '80px', color: colors.text.secondary }}>
                    Away Bet:
                  </Typography>
                  <Box sx={{ flexGrow: 1, ml: 1 }}>
                    <LinearProgress 
                      variant="determinate" 
                      value={awayStakePercent} 
                      sx={{ 
                        height: 10, 
                        borderRadius: 5,
                        backgroundColor: colors.progressBar.bg,
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: colors.progressBar.away
                        }
                      }} 
                    />
                  </Box>
                  <Typography variant="body2" sx={{ ml: 2, fontWeight: 600, minWidth: '70px', textAlign: 'right', color: colors.text.primary }}>
                    {hasArbitrageOpportunity ? arbitrage.awayStake.toFixed(2) : '0.00'} units
                  </Typography>
                </Box>
              </Box>
            </Grid>
          </Grid>
        </Box>
        
        <Box>
          <Typography variant="h6" gutterBottom sx={{ color: colors.text.primary, fontWeight: 600 }}>
            Potential Returns
          </Typography>
          
          <Grid container spacing={2}>
            <Grid item xs={4}>
              <Box sx={{ 
                textAlign: 'center', 
                p: 1.5, 
                backgroundColor: hasArbitrageOpportunity ? 'rgba(4, 120, 87, 0.05)' : colors.background, 
                borderRadius: 2,
                border: hasArbitrageOpportunity ? `1px solid ${colors.success}` : `1px solid ${colors.lightBorder}`
              }}>
                <Typography variant="body2" color={colors.text.secondary}>If Home Wins</Typography>
                <Typography variant="h6" sx={{ fontWeight: 600, color: hasArbitrageOpportunity ? colors.success : colors.text.primary }}>
                  {hasArbitrageOpportunity 
                    ? `${(100 + arbitrage.profit).toFixed(2)} units` 
                    : 'N/A'}
                </Typography>
              </Box>
            </Grid>
            
            <Grid item xs={4}>
              <Box sx={{ 
                textAlign: 'center', 
                p: 1.5, 
                backgroundColor: hasArbitrageOpportunity ? 'rgba(4, 120, 87, 0.05)' : colors.background, 
                borderRadius: 2,
                border: hasArbitrageOpportunity ? `1px solid ${colors.success}` : `1px solid ${colors.lightBorder}`
              }}>
                <Typography variant="body2" color={colors.text.secondary}>If Draw</Typography>
                <Typography variant="h6" sx={{ fontWeight: 600, color: hasArbitrageOpportunity ? colors.success : colors.text.primary }}>
                  {hasArbitrageOpportunity 
                    ? `${(100 + arbitrage.profit).toFixed(2)} units` 
                    : 'N/A'}
                </Typography>
              </Box>
            </Grid>
            
            <Grid item xs={4}>
              <Box sx={{ 
                textAlign: 'center', 
                p: 1.5, 
                backgroundColor: hasArbitrageOpportunity ? 'rgba(4, 120, 87, 0.05)' : colors.background, 
                borderRadius: 2,
                border: hasArbitrageOpportunity ? `1px solid ${colors.success}` : `1px solid ${colors.lightBorder}`
              }}>
                <Typography variant="body2" color={colors.text.secondary}>If Away Wins</Typography>
                <Typography variant="h6" sx={{ fontWeight: 600, color: hasArbitrageOpportunity ? colors.success : colors.text.primary }}>
                  {hasArbitrageOpportunity 
                    ? `${(100 + arbitrage.profit).toFixed(2)} units` 
                    : 'N/A'}
                </Typography>
              </Box>
            </Grid>
          </Grid>
          
          {hasArbitrageOpportunity && (
            <Typography variant="body2" sx={{ mt: 2, fontStyle: 'italic', color: colors.text.light }}>
              * Assuming timely placement of all bets before odds change
            </Typography>
          )}
        </Box>
      </CardContent>
    </Card>
  );
};

export default ArbitrageCard; 