import React from 'react';
import { Container, Typography, Box, Paper } from '@mui/material';

const Integrations: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Integrations
      </Typography>
      <Paper sx={{ p: 4, textAlign: 'center' }}>
        <Typography variant="h6" color="text.secondary">
          Platform integrations coming soon...
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
          Connect with GitHub, Google Docs, and YouTube for seamless assignment management.
        </Typography>
      </Paper>
    </Container>
  );
};

export default Integrations;
