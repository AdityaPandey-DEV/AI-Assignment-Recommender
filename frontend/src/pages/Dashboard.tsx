import React from 'react';
import {
  Container,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Paper,
} from '@mui/material';
import {
  Lightbulb,
  Feedback,
  Integration,
  Assignment,
  TrendingUp,
  Schedule,
  School,
} from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  // Mock data - in a real app, this would come from API calls
  const stats = {
    totalAssignments: 12,
    completedAssignments: 8,
    averageScore: 87.5,
    timeSaved: 24, // hours
  };

  const recentAssignments = [
    {
      id: 1,
      title: 'Database Design Project',
      course: 'DBMS',
      status: 'completed',
      grade: 92,
      dueDate: '2023-12-15',
    },
    {
      id: 2,
      title: 'Machine Learning Model',
      course: 'ML',
      status: 'in_progress',
      grade: null,
      dueDate: '2023-12-20',
    },
    {
      id: 3,
      title: 'Web API Development',
      course: 'Web Dev',
      status: 'pending',
      grade: null,
      dueDate: '2023-12-25',
    },
  ];

  const quickActions = [
    {
      title: 'Get Recommendations',
      description: 'Find your next assignment topic',
      icon: <Lightbulb />,
      color: 'primary',
      action: () => navigate('/recommendations'),
    },
    {
      title: 'Get Feedback',
      description: 'Review your work with AI',
      icon: <Feedback />,
      color: 'secondary',
      action: () => navigate('/feedback'),
    },
    {
      title: 'Manage Integrations',
      description: 'Connect GitHub, Google Docs',
      icon: <Integration />,
      color: 'success',
      action: () => navigate('/integrations'),
    },
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'success';
      case 'in_progress': return 'warning';
      case 'pending': return 'default';
      default: return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Welcome back, {user?.full_name}!
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 4 }}>
        Here's what's happening with your assignments
      </Typography>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Assignment color="primary" sx={{ mr: 2 }} />
                <Box>
                  <Typography variant="h4">{stats.totalAssignments}</Typography>
                  <Typography color="text.secondary">Total Assignments</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <TrendingUp color="success" sx={{ mr: 2 }} />
                <Box>
                  <Typography variant="h4">{stats.completedAssignments}</Typography>
                  <Typography color="text.secondary">Completed</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <School color="info" sx={{ mr: 2 }} />
                <Box>
                  <Typography variant="h4">{stats.averageScore}%</Typography>
                  <Typography color="text.secondary">Average Score</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Schedule color="warning" sx={{ mr: 2 }} />
                <Box>
                  <Typography variant="h4">{stats.timeSaved}h</Typography>
                  <Typography color="text.secondary">Time Saved</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Quick Actions */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Grid container spacing={2}>
                {quickActions.map((action, index) => (
                  <Grid item xs={12} key={index}>
                    <Paper
                      sx={{
                        p: 2,
                        cursor: 'pointer',
                        '&:hover': { backgroundColor: 'action.hover' },
                      }}
                      onClick={action.action}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center' }}>
                        <Box sx={{ color: `${action.color}.main`, mr: 2 }}>
                          {action.icon}
                        </Box>
                        <Box>
                          <Typography variant="subtitle1">
                            {action.title}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            {action.description}
                          </Typography>
                        </Box>
                      </Box>
                    </Paper>
                  </Grid>
                ))}
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Assignments */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Assignments
              </Typography>
              <List>
                {recentAssignments.map((assignment) => (
                  <ListItem key={assignment.id} divider>
                    <ListItemIcon>
                      <Assignment />
                    </ListItemIcon>
                    <ListItemText
                      primary={assignment.title}
                      secondary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5 }}>
                          <Chip
                            label={assignment.course}
                            size="small"
                            variant="outlined"
                          />
                          <Chip
                            label={assignment.status}
                            size="small"
                            color={getStatusColor(assignment.status)}
                          />
                          {assignment.grade && (
                            <Chip
                              label={`${assignment.grade}%`}
                              size="small"
                              color="primary"
                            />
                          )}
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
              <CardActions>
                <Button size="small" onClick={() => navigate('/assignments')}>
                  View All Assignments
                </Button>
              </CardActions>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
