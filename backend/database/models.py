"""
Database models for the AI Assignment Recommender System
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    courses = relationship("Course", back_populates="user")
    assignments = relationship("Assignment", back_populates="user")
    recommendations = relationship("Recommendation", back_populates="user")


class Course(Base):
    """Course model"""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, nullable=False)
    description = Column(Text)
    semester = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="courses")
    assignments = relationship("Assignment", back_populates="course")


class Assignment(Base):
    """Assignment model"""
    __tablename__ = "assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    topic = Column(String, nullable=False)
    difficulty_level = Column(String, nullable=False)  # beginner, intermediate, advanced
    estimated_time = Column(Integer)  # in hours
    status = Column(String, default="pending")  # pending, in_progress, completed
    grade = Column(Float)
    feedback = Column(Text)
    github_url = Column(String)
    google_docs_url = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="assignments")
    course = relationship("Course", back_populates="assignments")
    resources = relationship("Resource", back_populates="assignment")


class Resource(Base):
    """Resource model for external links"""
    __tablename__ = "resources"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    resource_type = Column(String, nullable=False)  # youtube, github, paper, documentation
    description = Column(Text)
    rating = Column(Float, default=0.0)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    assignment = relationship("Assignment", back_populates="resources")


class Recommendation(Base):
    """AI-generated recommendation model"""
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    prompt = Column(Text, nullable=False)
    response = Column(JSON, nullable=False)  # Store the full AI response
    topic = Column(String, nullable=False)
    difficulty_level = Column(String, nullable=False)
    estimated_time = Column(Integer)
    resources = Column(JSON)  # Store recommended resources
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="recommendations")


class Feedback(Base):
    """AI feedback model"""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    content = Column(Text, nullable=False)  # The content being reviewed
    feedback_type = Column(String, nullable=False)  # code, essay, presentation
    ai_feedback = Column(JSON, nullable=False)  # Store AI analysis
    score = Column(Float)  # Overall score if applicable
    suggestions = Column(JSON)  # Improvement suggestions
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    assignment = relationship("Assignment")
