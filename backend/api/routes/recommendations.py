"""
Recommendation API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from database.database import get_db
from database.models import User, Recommendation, Assignment
from ai_models.recommendation_engine import RecommendationEngine
from core.auth import get_current_user

router = APIRouter()


class RecommendationRequest(BaseModel):
    """Request model for assignment recommendations"""
    prompt: str
    course_code: Optional[str] = None
    difficulty_preference: Optional[str] = None
    time_constraint: Optional[int] = None  # in hours


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    topic: str
    description: str
    difficulty_level: str
    estimated_time: int
    resources: List[dict]
    sample_outline: List[str]
    learning_objectives: List[str]


@router.post("/", response_model=RecommendationResponse)
async def get_recommendation(
    request: RecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-powered assignment recommendations"""
    try:
        # Initialize recommendation engine
        engine = RecommendationEngine()
        
        # Get user's previous assignments for context
        previous_assignments = db.query(Assignment).filter(
            Assignment.user_id == current_user.id
        ).all()
        
        # Generate recommendation
        recommendation = await engine.generate_recommendation(
            prompt=request.prompt,
            user_context={
                "previous_assignments": [a.topic for a in previous_assignments],
                "course_code": request.course_code,
                "difficulty_preference": request.difficulty_preference,
                "time_constraint": request.time_constraint
            }
        )
        
        # Save recommendation to database
        db_recommendation = Recommendation(
            prompt=request.prompt,
            response=recommendation,
            topic=recommendation["topic"],
            difficulty_level=recommendation["difficulty_level"],
            estimated_time=recommendation["estimated_time"],
            resources=recommendation["resources"],
            user_id=current_user.id
        )
        db.add(db_recommendation)
        db.commit()
        
        return RecommendationResponse(**recommendation)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendation: {str(e)}"
        )


@router.get("/history")
async def get_recommendation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """Get user's recommendation history"""
    recommendations = db.query(Recommendation).filter(
        Recommendation.user_id == current_user.id
    ).order_by(Recommendation.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": rec.id,
            "prompt": rec.prompt,
            "topic": rec.topic,
            "difficulty_level": rec.difficulty_level,
            "estimated_time": rec.estimated_time,
            "created_at": rec.created_at
        }
        for rec in recommendations
    ]


@router.get("/topics/{course_code}")
async def get_course_topics(
    course_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get popular topics for a specific course"""
    # This would typically query a knowledge base or use AI to suggest topics
    # For now, returning sample data
    sample_topics = {
        "CS101": [
            "Basic Programming Concepts",
            "Data Structures and Algorithms",
            "Object-Oriented Programming",
            "Database Design",
            "Web Development"
        ],
        "DBMS": [
            "Database Normalization",
            "SQL Query Optimization",
            "NoSQL vs SQL",
            "Database Security",
            "Data Warehousing"
        ],
        "ML": [
            "Linear Regression",
            "Classification Algorithms",
            "Neural Networks",
            "Data Preprocessing",
            "Model Evaluation"
        ]
    }
    
    return {
        "course_code": course_code,
        "topics": sample_topics.get(course_code.upper(), [])
    }
