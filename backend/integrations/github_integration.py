"""
GitHub API integration for repository management
"""

from github import Github
from typing import List, Dict, Any
import asyncio
from core.config import settings


class GitHubIntegration:
    """GitHub API integration for assignment management"""
    
    def __init__(self):
        self.github = Github(settings.GITHUB_TOKEN) if settings.GITHUB_TOKEN else None
    
    async def create_repository(
        self, 
        name: str, 
        description: str, 
        private: bool = True
    ) -> Dict[str, Any]:
        """Create a new GitHub repository"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            # Get authenticated user
            user = self.github.get_user()
            
            # Create repository
            repo = user.create_repo(
                name=name,
                description=description,
                private=private,
                auto_init=True  # Initialize with README
            )
            
            return {
                "id": repo.id,
                "name": repo.name,
                "full_name": repo.full_name,
                "html_url": repo.html_url,
                "clone_url": repo.clone_url,
                "description": repo.description,
                "private": repo.private
            }
            
        except Exception as e:
            raise Exception(f"Failed to create repository: {str(e)}")
    
    async def get_user_repositories(self) -> List[Dict[str, Any]]:
        """Get user's repositories"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            user = self.github.get_user()
            repos = user.get_repos(sort="updated", direction="desc")
            
            return [
                {
                    "id": repo.id,
                    "name": repo.name,
                    "full_name": repo.full_name,
                    "html_url": repo.html_url,
                    "description": repo.description,
                    "private": repo.private,
                    "updated_at": repo.updated_at.isoformat(),
                    "language": repo.language
                }
                for repo in repos[:20]  # Limit to 20 most recent
            ]
            
        except Exception as e:
            raise Exception(f"Failed to fetch repositories: {str(e)}")
    
    async def search_repositories(
        self, 
        query: str, 
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """Search for repositories by topic"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            # Search repositories
            repos = self.github.search_repositories(
                query=query,
                sort="stars",
                order="desc"
            )
            
            results = []
            for repo in repos[:max_results]:
                results.append({
                    "name": repo.name,
                    "full_name": repo.full_name,
                    "html_url": repo.html_url,
                    "description": repo.description,
                    "stars": repo.stargazers_count,
                    "language": repo.language,
                    "updated_at": repo.updated_at.isoformat()
                })
            
            return results
            
        except Exception as e:
            raise Exception(f"Failed to search repositories: {str(e)}")
    
    async def create_issue(
        self, 
        repo_name: str, 
        title: str, 
        body: str
    ) -> Dict[str, Any]:
        """Create an issue in a repository"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            user = self.github.get_user()
            repo = user.get_repo(repo_name)
            
            issue = repo.create_issue(title=title, body=body)
            
            return {
                "id": issue.id,
                "number": issue.number,
                "title": issue.title,
                "html_url": issue.html_url,
                "state": issue.state
            }
            
        except Exception as e:
            raise Exception(f"Failed to create issue: {str(e)}")
    
    async def get_repository_files(
        self, 
        repo_name: str, 
        path: str = ""
    ) -> List[Dict[str, Any]]:
        """Get files from a repository"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            user = self.github.get_user()
            repo = user.get_repo(repo_name)
            
            contents = repo.get_contents(path)
            
            files = []
            for content in contents:
                files.append({
                    "name": content.name,
                    "path": content.path,
                    "type": content.type,
                    "size": content.size,
                    "download_url": content.download_url
                })
            
            return files
            
        except Exception as e:
            raise Exception(f"Failed to get repository files: {str(e)}")
    
    async def create_file(
        self, 
        repo_name: str, 
        path: str, 
        content: str, 
        message: str
    ) -> Dict[str, Any]:
        """Create a file in a repository"""
        if not self.github:
            raise Exception("GitHub token not configured")
        
        try:
            user = self.github.get_user()
            repo = user.get_repo(repo_name)
            
            # Create file
            file = repo.create_file(
                path=path,
                message=message,
                content=content
            )
            
            return {
                "sha": file["commit"].sha,
                "html_url": file["content"].html_url,
                "path": file["content"].path
            }
            
        except Exception as e:
            raise Exception(f"Failed to create file: {str(e)}")
