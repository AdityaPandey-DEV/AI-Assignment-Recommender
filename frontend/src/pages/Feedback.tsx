import React from 'react';
import { Container, Typography, Box, Paper } from '@mui/material';

const Feedback: React.FC = () => {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        AI Feedback
      </Typography>
      <Paper sx={{ p: 4, textAlign: 'center' }}>
        <Typography variant="h6" color="text.secondary">
          AI Feedback feature coming soon...
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
          Upload your assignments and get AI-powered feedback on code, essays, and presentations.
        </Typography>
      </Paper>
    </Container>
  );
};

export default Feedback;
