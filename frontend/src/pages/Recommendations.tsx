import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  TextField,
  Button,
  Card,
  CardContent,
  Grid,
  Chip,
  CircularProgress,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Paper,
} from '@mui/material';
import {
  Lightbulb,
  Schedule,
  School,
  Link,
  CheckCircle,
  PlayArrow,
  Code,
  Description,
} from '@mui/icons-material';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import axios from 'axios';

interface Recommendation {
  topic: string;
  description: string;
  difficulty_level: string;
  estimated_time: number;
  resources: Array<{
    title: string;
    url: string;
    type: string;
    description: string;
  }>;
  sample_outline: string[];
  learning_objectives: string[];
}

const Recommendations: React.FC = () => {
  const [prompt, setPrompt] = useState('');
  const [courseCode, setCourseCode] = useState('');
  const [difficulty, setDifficulty] = useState('');
  const [timeConstraint, setTimeConstraint] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState('');

  const queryClient = useQueryClient();

  // Get recommendation history
  const { data: history } = useQuery(
    'recommendation-history',
    async () => {
      const response = await axios.get('/api/recommendations/history');
      return response.data;
    }
  );

  // Generate recommendation mutation
  const generateRecommendation = useMutation(
    async (data: any) => {
      const response = await axios.post('/api/recommendations/', data);
      return response.data;
    },
    {
      onSuccess: () => {
        queryClient.invalidateQueries('recommendation-history');
        setError('');
      },
      onError: (error: any) => {
        setError(error.response?.data?.detail || 'Failed to generate recommendation');
      },
    }
  );

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setIsGenerating(true);
    setError('');

    try {
      await generateRecommendation.mutateAsync({
        prompt: prompt.trim(),
        course_code: courseCode || undefined,
        difficulty_preference: difficulty || undefined,
        time_constraint: timeConstraint ? parseInt(timeConstraint) : undefined,
      });
    } finally {
      setIsGenerating(false);
    }
  };

  const getDifficultyColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'beginner': return 'success';
      case 'intermediate': return 'warning';
      case 'advanced': return 'error';
      default: return 'default';
    }
  };

  const getResourceIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case 'youtube':
      case 'video':
        return <PlayArrow />;
      case 'github':
      case 'code':
        return <Code />;
      case 'documentation':
      case 'tutorial':
        return <Description />;
      default:
        return <Link />;
    }
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom sx={{ mb: 4 }}>
        <Lightbulb sx={{ mr: 2, verticalAlign: 'middle' }} />
        Assignment Recommendations
      </Typography>

      {/* Recommendation Form */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            What kind of assignment are you looking for?
          </Typography>
          <Box component="form" onSubmit={handleSubmit}>
            <TextField
              fullWidth
              multiline
              rows={3}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="e.g., Recommend a project for my DBMS lab that's innovative but easy to demo"
              sx={{ mb: 3 }}
              disabled={isGenerating}
            />
            
            <Grid container spacing={2} sx={{ mb: 3 }}>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Course Code (optional)"
                  value={courseCode}
                  onChange={(e) => setCourseCode(e.target.value)}
                  placeholder="e.g., CS101, DBMS"
                  disabled={isGenerating}
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <FormControl fullWidth disabled={isGenerating}>
                  <InputLabel>Difficulty Preference</InputLabel>
                  <Select
                    value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value)}
                    label="Difficulty Preference"
                  >
                    <MenuItem value="">Any</MenuItem>
                    <MenuItem value="beginner">Beginner</MenuItem>
                    <MenuItem value="intermediate">Intermediate</MenuItem>
                    <MenuItem value="advanced">Advanced</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Time Constraint (hours)"
                  type="number"
                  value={timeConstraint}
                  onChange={(e) => setTimeConstraint(e.target.value)}
                  placeholder="e.g., 10"
                  disabled={isGenerating}
                />
              </Grid>
            </Grid>

            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            <Button
              type="submit"
              variant="contained"
              size="large"
              disabled={isGenerating || !prompt.trim()}
              startIcon={isGenerating ? <CircularProgress size={20} /> : <Lightbulb />}
            >
              {isGenerating ? 'Generating...' : 'Get Recommendation'}
            </Button>
          </Box>
        </CardContent>
      </Card>

      {/* Current Recommendation */}
      {generateRecommendation.data && (
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h5" gutterBottom>
              {generateRecommendation.data.topic}
            </Typography>
            
            <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
              <Chip
                icon={<School />}
                label={generateRecommendation.data.difficulty_level}
                color={getDifficultyColor(generateRecommendation.data.difficulty_level)}
                variant="outlined"
              />
              <Chip
                icon={<Schedule />}
                label={`${generateRecommendation.data.estimated_time} hours`}
                variant="outlined"
              />
            </Box>

            <Typography variant="body1" sx={{ mb: 3 }}>
              {generateRecommendation.data.description}
            </Typography>

            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Learning Objectives
                </Typography>
                <List dense>
                  {generateRecommendation.data.learning_objectives.map((objective, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <CheckCircle color="primary" />
                      </ListItemIcon>
                      <ListItemText primary={objective} />
                    </ListItem>
                  ))}
                </List>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Typography variant="h6" gutterBottom>
                  Sample Outline
                </Typography>
                <List dense>
                  {generateRecommendation.data.sample_outline.map((step, index) => (
                    <ListItem key={index}>
                      <ListItemText 
                        primary={`${index + 1}. ${step}`}
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                    </ListItem>
                  ))}
                </List>
              </Grid>
            </Grid>

            <Divider sx={{ my: 3 }} />

            <Typography variant="h6" gutterBottom>
              Recommended Resources
            </Typography>
            <Grid container spacing={2}>
              {generateRecommendation.data.resources.map((resource, index) => (
                <Grid item xs={12} sm={6} md={4} key={index}>
                  <Paper
                    sx={{
                      p: 2,
                      cursor: 'pointer',
                      '&:hover': { backgroundColor: 'primary.50' },
                    }}
                    onClick={() => window.open(resource.url, '_blank')}
                  >
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      {getResourceIcon(resource.type)}
                      <Typography variant="subtitle2" sx={{ ml: 1 }}>
                        {resource.title}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary">
                      {resource.description}
                    </Typography>
                  </Paper>
                </Grid>
              ))}
            </Grid>
          </CardContent>
        </Card>
      )}

      {/* Recommendation History */}
      {history && history.length > 0 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Recent Recommendations
            </Typography>
            <List>
              {history.map((item: any) => (
                <ListItem key={item.id} divider>
                  <ListItemText
                    primary={item.topic}
                    secondary={`${item.difficulty_level} • ${item.estimated_time} hours • ${new Date(item.created_at).toLocaleDateString()}`}
                  />
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default Recommendations;
