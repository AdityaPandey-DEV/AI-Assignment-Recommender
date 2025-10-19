"""
Google Docs API integration for document management
"""

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from typing import Dict, Any, Optional
import os
import pickle
from core.config import settings


class GoogleDocsIntegration:
    """Google Docs API integration for assignment document management"""
    
    def __init__(self):
        self.docs_service = None
        self.drive_service = None
        self.credentials = None
        self._setup_services()
    
    def _setup_services(self):
        """Setup Google API services"""
        try:
            # Load credentials if they exist
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'rb') as token:
                    self.credentials = pickle.load(token)
            
            # If there are no valid credentials, create OAuth flow
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    self.credentials.refresh(Request())
                else:
                    flow = Flow.from_client_config(
                        {
                            "web": {
                                "client_id": settings.GOOGLE_CLIENT_ID,
                                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                                "token_uri": "https://oauth2.googleapis.com/token",
                                "redirect_uris": ["http://localhost:8000/auth/google/callback"]
                            }
                        },
                        scopes=[
                            'https://www.googleapis.com/auth/documents',
                            'https://www.googleapis.com/auth/drive.file'
                        ]
                    )
                    flow.redirect_uri = 'http://localhost:8000/auth/google/callback'
                    auth_url, _ = flow.authorization_url(prompt='consent')
                    # In a real app, you'd redirect the user to auth_url
                    print(f"Please visit this URL to authorize the application: {auth_url}")
                
                # Save credentials for future use
                with open('token.pickle', 'wb') as token:
                    pickle.dump(self.credentials, token)
            
            # Build services
            self.docs_service = build('docs', 'v1', credentials=self.credentials)
            self.drive_service = build('drive', 'v3', credentials=self.credentials)
            
        except Exception as e:
            print(f"Failed to setup Google services: {str(e)}")
    
    async def create_document(
        self, 
        title: str, 
        content: str = ""
    ) -> Dict[str, Any]:
        """Create a new Google Doc"""
        if not self.docs_service:
            raise Exception("Google Docs service not configured")
        
        try:
            # Create document
            document = {
                'title': title
            }
            
            doc = self.docs_service.documents().create(body=document).execute()
            document_id = doc.get('documentId')
            
            # Add content if provided
            if content:
                await self.update_document_content(document_id, content)
            
            # Get document URL
            document_url = f"https://docs.google.com/document/d/{document_id}/edit"
            
            return {
                'document_id': document_id,
                'document_url': document_url,
                'title': title
            }
            
        except Exception as e:
            raise Exception(f"Failed to create document: {str(e)}")
    
    async def update_document_content(
        self, 
        document_id: str, 
        content: str
    ) -> Dict[str, Any]:
        """Update document content"""
        if not self.docs_service:
            raise Exception("Google Docs service not configured")
        
        try:
            # Prepare content for insertion
            requests = [
                {
                    'insertText': {
                        'location': {
                            'index': 1,
                        },
                        'text': content
                    }
                }
            ]
            
            # Execute the request
            result = self.docs_service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': requests}
            ).execute()
            
            return {
                'success': True,
                'revision_id': result.get('revisionId')
            }
            
        except Exception as e:
            raise Exception(f"Failed to update document: {str(e)}")
    
    async def get_document_content(self, document_id: str) -> Dict[str, Any]:
        """Get document content"""
        if not self.docs_service:
            raise Exception("Google Docs service not configured")
        
        try:
            doc = self.docs_service.documents().get(documentId=document_id).execute()
            
            # Extract text content
            content = ""
            for element in doc.get('body', {}).get('content', []):
                if 'paragraph' in element:
                    for text_run in element['paragraph'].get('elements', []):
                        if 'textRun' in text_run:
                            content += text_run['textRun'].get('content', '')
            
            return {
                'title': doc.get('title', ''),
                'content': content,
                'document_id': document_id
            }
            
        except Exception as e:
            raise Exception(f"Failed to get document content: {str(e)}")
    
    async def share_document(
        self, 
        document_id: str, 
        email: str, 
        role: str = "writer"
    ) -> Dict[str, Any]:
        """Share document with specific user"""
        if not self.drive_service:
            raise Exception("Google Drive service not configured")
        
        try:
            permission = {
                'type': 'user',
                'role': role,
                'emailAddress': email
            }
            
            result = self.drive_service.permissions().create(
                fileId=document_id,
                body=permission,
                fields='id'
            ).execute()
            
            return {
                'success': True,
                'permission_id': result.get('id')
            }
            
        except Exception as e:
            raise Exception(f"Failed to share document: {str(e)}")
    
    async def get_user_documents(self) -> list:
        """Get user's Google Docs"""
        if not self.drive_service:
            raise Exception("Google Drive service not configured")
        
        try:
            results = self.drive_service.files().list(
                q="mimeType='application/vnd.google-apps.document'",
                pageSize=20,
                fields="nextPageToken, files(id, name, createdTime, modifiedTime, webViewLink)"
            ).execute()
            
            documents = []
            for file in results.get('files', []):
                documents.append({
                    'id': file['id'],
                    'name': file['name'],
                    'created_time': file.get('createdTime'),
                    'modified_time': file.get('modifiedTime'),
                    'url': file.get('webViewLink')
                })
            
            return documents
            
        except Exception as e:
            raise Exception(f"Failed to get documents: {str(e)}")
    
    async def create_document_from_template(
        self, 
        title: str, 
        template_content: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create document from a template structure"""
        if not self.docs_service:
            raise Exception("Google Docs service not configured")
        
        try:
            # Create document
            document = {
                'title': title
            }
            
            doc = self.docs_service.documents().create(body=document).execute()
            document_id = doc.get('documentId')
            
            # Build content structure
            requests = []
            index = 1
            
            # Add title
            if 'title' in template_content:
                requests.append({
                    'insertText': {
                        'location': {'index': index},
                        'text': template_content['title'] + '\n\n'
                    }
                })
                index += len(template_content['title']) + 2
            
            # Add sections
            for section in template_content.get('sections', []):
                requests.append({
                    'insertText': {
                        'location': {'index': index},
                        'text': f"{section['heading']}\n{section['content']}\n\n"
                    }
                })
                index += len(section['heading']) + len(section['content']) + 3
            
            # Execute batch update
            if requests:
                self.docs_service.documents().batchUpdate(
                    documentId=document_id,
                    body={'requests': requests}
                ).execute()
            
            document_url = f"https://docs.google.com/document/d/{document_id}/edit"
            
            return {
                'document_id': document_id,
                'document_url': document_url,
                'title': title
            }
            
        except Exception as e:
            raise Exception(f"Failed to create document from template: {str(e)}")
