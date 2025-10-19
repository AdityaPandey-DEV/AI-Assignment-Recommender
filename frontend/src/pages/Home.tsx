import React from 'react';
import {
  Container,
  Typography,
  Box,
  Button,
  Grid,
  Card,
  CardContent,
  CardActions,
  Paper,
  Chip,
} from '@mui/material';
import {
  Lightbulb,
  Feedback,
  Integration,
  Speed,
  School,
  Psychology,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Home: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  const features = [
    {
      icon: <Lightbulb sx={{ fontSize: 40, color: 'primary.main' }} />,
      title: 'Smart Recommendations',
      description: 'Get AI-powered assignment suggestions based on your course, previous work, and learning goals.',
    },
    {
      icon: <Feedback sx={{ fontSize: 40, color: 'secondary.main' }} />,
      title: 'AI Feedback',
      description: 'Receive detailed feedback on your code, essays, and presentations to improve your work.',
    },
    {
      icon: <Integration sx={{ fontSize: 40, color: 'success.main' }} />,
      title: 'Platform Integration',
      description: 'Seamlessly integrate with GitHub, Google Docs, and YouTube for a complete workflow.',
    },
    {
      icon: <Speed sx={{ fontSize: 40, color: 'warning.main' }} />,
      title: 'Time Estimation',
      description: 'Get accurate time estimates for assignments to better plan your schedule.',
    },
    {
      icon: <School sx={{ fontSize: 40, color: 'info.main' }} />,
      title: 'Learning Resources',
      description: 'Access curated YouTube videos, GitHub repos, and research papers for each topic.',
    },
    {
      icon: <Psychology sx={{ fontSize: 40, color: 'error.main' }} />,
      title: 'Difficulty Assessment',
      description: 'Understand assignment complexity and get personalized difficulty recommendations.',
    },
  ];

  const examplePrompts = [
    "Recommend a project for my DBMS lab that's innovative but easy to demo",
    "Suggest a machine learning assignment for beginners with good documentation",
    "Find resources for building a REST API with authentication",
    "Help me choose a data science project that showcases multiple skills",
  ];

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          py: 8,
          textAlign: 'center',
        }}
      >
        <Container maxWidth="md">
          <Typography variant="h2" component="h1" gutterBottom sx={{ fontWeight: 'bold' }}>
            AI-Powered Assignment Recommender
          </Typography>
          <Typography variant="h5" sx={{ mb: 4, opacity: 0.9 }}>
            Make assignment selection, planning, and improvement smarter, faster, and more personalized
          </Typography>
          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
            {user ? (
              <Button
                variant="contained"
                size="large"
                sx={{ 
                  backgroundColor: 'white', 
                  color: 'primary.main',
                  '&:hover': { backgroundColor: 'grey.100' }
                }}
                onClick={() => navigate('/dashboard')}
              >
                Go to Dashboard
              </Button>
            ) : (
              <>
                <Button
                  variant="contained"
                  size="large"
                  sx={{ 
                    backgroundColor: 'white', 
                    color: 'primary.main',
                    '&:hover': { backgroundColor: 'grey.100' }
                  }}
                  onClick={() => navigate('/register')}
                >
                  Get Started
                </Button>
                <Button
                  variant="outlined"
                  size="large"
                  sx={{ 
                    borderColor: 'white', 
                    color: 'white',
                    '&:hover': { 
                      borderColor: 'white', 
                      backgroundColor: 'rgba(255,255,255,0.1)' 
                    }
                  }}
                  onClick={() => navigate('/login')}
                >
                  Sign In
                </Button>
              </>
            )}
          </Box>
        </Container>
      </Box>

      {/* Features Section */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <Typography variant="h3" component="h2" textAlign="center" gutterBottom sx={{ mb: 6 }}>
          Features
        </Typography>
        <Grid container spacing={4}>
          {features.map((feature, index) => (
            <Grid item xs={12} md={6} lg={4} key={index}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1, textAlign: 'center', pt: 3 }}>
                  <Box sx={{ mb: 2 }}>
                    {feature.icon}
                  </Box>
                  <Typography variant="h5" component="h3" gutterBottom>
                    {feature.title}
                  </Typography>
                  <Typography variant="body1" color="text.secondary">
                    {feature.description}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* Example Prompts Section */}
      <Box sx={{ backgroundColor: 'grey.50', py: 8 }}>
        <Container maxWidth="md">
          <Typography variant="h3" component="h2" textAlign="center" gutterBottom sx={{ mb: 4 }}>
            Try These Prompts
          </Typography>
          <Typography variant="h6" textAlign="center" color="text.secondary" sx={{ mb: 4 }}>
            Simply describe what you're looking for in natural language
          </Typography>
          <Grid container spacing={2}>
            {examplePrompts.map((prompt, index) => (
              <Grid item xs={12} sm={6} key={index}>
                <Paper
                  sx={{
                    p: 2,
                    cursor: 'pointer',
                    '&:hover': {
                      backgroundColor: 'primary.50',
                      transform: 'translateY(-2px)',
                      transition: 'all 0.2s ease-in-out',
                    },
                  }}
                  onClick={() => user ? navigate('/recommendations') : navigate('/register')}
                >
                  <Typography variant="body1" sx={{ fontStyle: 'italic' }}>
                    "{prompt}"
                  </Typography>
                </Paper>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* CTA Section */}
      <Container maxWidth="md" sx={{ py: 8, textAlign: 'center' }}>
        <Typography variant="h3" component="h2" gutterBottom>
          Ready to Get Started?
        </Typography>
        <Typography variant="h6" color="text.secondary" sx={{ mb: 4 }}>
          Join thousands of students who are making their assignments smarter and more efficient
        </Typography>
        {!user && (
          <Button
            variant="contained"
            size="large"
            onClick={() => navigate('/register')}
            sx={{ px: 4, py: 1.5 }}
          >
            Create Your Account
          </Button>
        )}
      </Container>
    </Box>
  );
};

export default Home;
