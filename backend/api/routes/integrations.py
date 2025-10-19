"""
Integration API routes for GitHub, Google Docs, and YouTube
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from database.database import get_db
from database.models import User, Assignment
from integrations.github_integration import GitHubIntegration
from integrations.youtube_integration import YouTubeIntegration
from integrations.google_docs_integration import GoogleDocsIntegration
from core.auth import get_current_user

router = APIRouter()


class GitHubRepoRequest(BaseModel):
    """Request model for GitHub repository operations"""
    assignment_id: int
    repo_name: str
    description: str
    is_private: bool = True


class ResourceSearchRequest(BaseModel):
    """Request model for resource search"""
    topic: str
    resource_type: str  # youtube, github, papers
    max_results: int = 10


@router.post("/github/create-repo")
async def create_github_repo(
    request: GitHubRepoRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a GitHub repository for an assignment"""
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
        
        # Initialize GitHub integration
        github = GitHubIntegration()
        
        # Create repository
        repo_data = await github.create_repository(
            name=request.repo_name,
            description=request.description,
            private=request.is_private
        )
        
        # Update assignment with GitHub URL
        assignment.github_url = repo_data["html_url"]
        db.commit()
        
        return {
            "message": "Repository created successfully",
            "repository": repo_data
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create repository: {str(e)}"
        )


@router.get("/github/repos")
async def get_user_repos(
    current_user: User = Depends(get_current_user)
):
    """Get user's GitHub repositories"""
    try:
        github = GitHubIntegration()
        repos = await github.get_user_repositories()
        
        return {
            "repositories": repos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch repositories: {str(e)}"
        )


@router.post("/resources/search")
async def search_resources(
    request: ResourceSearchRequest,
    current_user: User = Depends(get_current_user)
):
    """Search for resources (YouTube, GitHub, papers)"""
    try:
        results = []
        
        if request.resource_type == "youtube":
            youtube = YouTubeIntegration()
            results = await youtube.search_videos(
                query=request.topic,
                max_results=request.max_results
            )
        elif request.resource_type == "github":
            github = GitHubIntegration()
            results = await github.search_repositories(
                query=request.topic,
                max_results=request.max_results
            )
        elif request.resource_type == "papers":
            # This would integrate with academic APIs like arXiv
            results = await search_academic_papers(request.topic, request.max_results)
        
        return {
            "topic": request.topic,
            "resource_type": request.resource_type,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search resources: {str(e)}"
        )


@router.post("/google-docs/create")
async def create_google_doc(
    assignment_id: int,
    title: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a Google Doc for an assignment"""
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
        
        # Initialize Google Docs integration
        docs = GoogleDocsIntegration()
        
        # Create document
        doc_data = await docs.create_document(
            title=title,
            content=f"Assignment: {assignment.title}\n\nTopic: {assignment.topic}\n\nDescription: {assignment.description or 'No description provided'}"
        )
        
        # Update assignment with Google Docs URL
        assignment.google_docs_url = doc_data["document_url"]
        db.commit()
        
        return {
            "message": "Document created successfully",
            "document": doc_data
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create document: {str(e)}"
        )


async def search_academic_papers(topic: str, max_results: int) -> List[dict]:
    """Search for academic papers (placeholder implementation)"""
    # This would integrate with arXiv API or similar
    return [
        {
            "title": f"Research Paper on {topic}",
            "authors": ["Author 1", "Author 2"],
            "abstract": f"This paper discusses various aspects of {topic}...",
            "url": "https://example.com/paper1",
            "published_date": "2023-01-01"
        }
    ]
