"""
Feedback API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from database.database import get_db
from database.models import User, Assignment, Feedback
from ai_models.feedback_generator import FeedbackGenerator
from core.auth import get_current_user

router = APIRouter()


class FeedbackRequest(BaseModel):
    """Request model for AI feedback"""
    assignment_id: int
    content: str
    feedback_type: str  # code, essay, presentation
    specific_areas: Optional[list] = None  # areas to focus on


class FeedbackResponse(BaseModel):
    """Response model for AI feedback"""
    overall_score: float
    strengths: list
    areas_for_improvement: list
    detailed_feedback: dict
    suggestions: list
    resources: list


@router.post("/", response_model=FeedbackResponse)
async def get_feedback(
    request: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI feedback on assignment content"""
    try:
        # Verify assignment belongs to user
        assignment = db.query(Assignment).filter(
            Assignment.id == request.assignment_id,
            Assignment.user_id == current_user.id
        ).first()
        
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assignment not found"
            )
        
        # Initialize feedback generator
        generator = FeedbackGenerator()
        
        # Generate feedback
        feedback = await generator.generate_feedback(
            content=request.content,
            feedback_type=request.feedback_type,
            assignment_context={
                "topic": assignment.topic,
                "difficulty_level": assignment.difficulty_level,
                "course": assignment.course.name if assignment.course else None
            },
            specific_areas=request.specific_areas
        )
        
        # Save feedback to database
        db_feedback = Feedback(
            assignment_id=request.assignment_id,
            content=request.content,
            feedback_type=request.feedback_type,
            ai_feedback=feedback,
            score=feedback.get("overall_score"),
            suggestions=feedback.get("suggestions", [])
        )
        db.add(db_feedback)
        db.commit()
        
        return FeedbackResponse(**feedback)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate feedback: {str(e)}"
        )


@router.post("/upload")
async def upload_file_for_feedback(
    assignment_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload file for AI feedback analysis"""
    try:
        # Verify assignment belongs to user
        assignment = db.query(Assignment).filter(
            Assignment.id == assignment_id,
            Assignment.user_id == current_user.id
        ).first()
        
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assignment not found"
            )
        
        # Read file content
        content = await file.read()
        
        # Determine feedback type based on file extension
        file_extension = file.filename.split('.')[-1].lower()
        feedback_type = "code" if file_extension in ["py", "js", "java", "cpp", "c", "cs"] else "document"
        
        # Initialize feedback generator
        generator = FeedbackGenerator()
        
        # Generate feedback
        feedback = await generator.generate_feedback(
            content=content.decode('utf-8'),
            feedback_type=feedback_type,
            assignment_context={
                "topic": assignment.topic,
                "difficulty_level": assignment.difficulty_level,
                "course": assignment.course.name if assignment.course else None
            }
        )
        
        # Save feedback to database
        db_feedback = Feedback(
            assignment_id=assignment_id,
            content=content.decode('utf-8'),
            feedback_type=feedback_type,
            ai_feedback=feedback,
            score=feedback.get("overall_score"),
            suggestions=feedback.get("suggestions", [])
        )
        db.add(db_feedback)
        db.commit()
        
        return FeedbackResponse(**feedback)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process file: {str(e)}"
        )


@router.get("/history/{assignment_id}")
async def get_feedback_history(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get feedback history for an assignment"""
    # Verify assignment belongs to user
    assignment = db.query(Assignment).filter(
        Assignment.id == assignment_id,
        Assignment.user_id == current_user.id
    ).first()
    
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    feedback_history = db.query(Feedback).filter(
        Feedback.assignment_id == assignment_id
    ).order_by(Feedback.created_at.desc()).all()
    
    return [
        {
            "id": fb.id,
            "feedback_type": fb.feedback_type,
            "score": fb.score,
            "created_at": fb.created_at,
            "suggestions_count": len(fb.suggestions) if fb.suggestions else 0
        }
        for fb in feedback_history
    ]
