import React from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { AppBar, Toolbar, Typography, Button, Container, Stack } from '@mui/material';
import SportsFootballIcon from '@mui/icons-material/SportsFootball';
import ShowChartIcon from '@mui/icons-material/ShowChart';

const Header = () => {
  return (
    <AppBar position="static">
      <Container maxWidth="lg">
        <Toolbar>
          <Stack direction="row" alignItems="center" spacing={1} sx={{ flexGrow: 1 }}>
            <SportsFootballIcon fontSize="large" />
            <ShowChartIcon fontSize="large" />
            <Typography 
              variant="h5" 
              component={RouterLink} 
              to="/" 
              sx={{
                textDecoration: 'none',
                color: 'inherit',
                fontWeight: 700,
                letterSpacing: 1
              }}
            >
              Football Arbitrage Analyzer
            </Typography>
          </Stack>
          <Stack direction="row" spacing={2}>
            <Button 
              color="inherit" 
              component={RouterLink} 
              to="/"
            >
              Match Analyzer
            </Button>
            <Button 
              color="inherit" 
              href="https://github.com/your-username/football-arbitrage-analyzer" 
              target="_blank"
            >
              GitHub
            </Button>
          </Stack>
        </Toolbar>
      </Container>
    </AppBar>
  );
};

export default Header; 