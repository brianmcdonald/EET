import React from 'react';
import { AppBar, Toolbar, Typography, Container, Box } from '@mui/material';

const Header: React.FC = () => {
  return (
    <AppBar position="static" elevation={3}>
      <Toolbar sx={{ py: 2 }}>
        <Container maxWidth="lg">
          <Box display="flex" flexDirection="column" alignItems="center" gap={2}>
            <Typography variant="h4" component="h1" fontWeight={700} color="white">
              DTM
            </Typography>
            <Typography variant="h6" component="p" color="rgba(255,255,255,0.9)" fontWeight={400}>
              Emergency Event Tracking
            </Typography>
          </Box>
        </Container>
      </Toolbar>
    </AppBar>
  );
};

export default Header;
