"""
YouTube API integration for educational video resources
"""

from googleapiclient.discovery import build
from typing import List, Dict, Any
from core.config import settings


class YouTubeIntegration:
    """YouTube API integration for finding educational videos"""
    
    def __init__(self):
        self.youtube = None
        if settings.YOUTUBE_API_KEY:
            self.youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)
    
    async def search_videos(
        self, 
        query: str, 
        max_results: int = 10,
        duration: str = "any"  # any, short, medium, long
    ) -> List[Dict[str, Any]]:
        """Search for educational videos on YouTube"""
        if not self.youtube:
            raise Exception("YouTube API key not configured")
        
        try:
            # Build search query with educational keywords
            search_query = f"{query} tutorial education learning"
            
            # Search parameters
            search_params = {
                'part': 'snippet',
                'q': search_query,
                'type': 'video',
                'maxResults': max_results,
                'order': 'relevance',
                'videoCategoryId': '27',  # Education category
                'videoDuration': duration
            }
            
            # Execute search
            search_response = self.youtube.search().list(**search_params).execute()
            
            videos = []
            for item in search_response['items']:
                video_id = item['id']['videoId']
                snippet = item['snippet']
                
                # Get additional video details
                video_details = self.youtube.videos().list(
                    part='statistics,contentDetails',
                    id=video_id
                ).execute()
                
                if video_details['items']:
                    stats = video_details['items'][0]['statistics']
                    content_details = video_details['items'][0]['contentDetails']
                    
                    videos.append({
                        'id': video_id,
                        'title': snippet['title'],
                        'description': snippet['description'][:200] + '...' if len(snippet['description']) > 200 else snippet['description'],
                        'channel_title': snippet['channelTitle'],
                        'published_at': snippet['publishedAt'],
                        'thumbnail_url': snippet['thumbnails']['high']['url'],
                        'url': f"https://www.youtube.com/watch?v={video_id}",
                        'duration': content_details['duration'],
                        'view_count': int(stats.get('viewCount', 0)),
                        'like_count': int(stats.get('likeCount', 0))
                    })
            
            return videos
            
        except Exception as e:
            raise Exception(f"Failed to search YouTube videos: {str(e)}")
    
    async def get_video_details(self, video_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific video"""
        if not self.youtube:
            raise Exception("YouTube API key not configured")
        
        try:
            response = self.youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=video_id
            ).execute()
            
            if not response['items']:
                raise Exception("Video not found")
            
            video = response['items'][0]
            snippet = video['snippet']
            stats = video['statistics']
            content_details = video['contentDetails']
            
            return {
                'id': video_id,
                'title': snippet['title'],
                'description': snippet['description'],
                'channel_title': snippet['channelTitle'],
                'published_at': snippet['publishedAt'],
                'thumbnail_url': snippet['thumbnails']['high']['url'],
                'url': f"https://www.youtube.com/watch?v={video_id}",
                'duration': content_details['duration'],
                'view_count': int(stats.get('viewCount', 0)),
                'like_count': int(stats.get('likeCount', 0)),
                'comment_count': int(stats.get('commentCount', 0)),
                'tags': snippet.get('tags', [])
            }
            
        except Exception as e:
            raise Exception(f"Failed to get video details: {str(e)}")
    
    async def search_channels(
        self, 
        query: str, 
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for educational channels"""
        if not self.youtube:
            raise Exception("YouTube API key not configured")
        
        try:
            search_response = self.youtube.search().list(
                part='snippet',
                q=f"{query} education channel",
                type='channel',
                maxResults=max_results,
                order='relevance'
            ).execute()
            
            channels = []
            for item in search_response['items']:
                channel_id = item['id']['channelId']
                snippet = item['snippet']
                
                # Get channel statistics
                channel_response = self.youtube.channels().list(
                    part='statistics',
                    id=channel_id
                ).execute()
                
                if channel_response['items']:
                    stats = channel_response['items'][0]['statistics']
                    
                    channels.append({
                        'id': channel_id,
                        'title': snippet['title'],
                        'description': snippet['description'][:200] + '...' if len(snippet['description']) > 200 else snippet['description'],
                        'thumbnail_url': snippet['thumbnails']['high']['url'],
                        'url': f"https://www.youtube.com/channel/{channel_id}",
                        'subscriber_count': int(stats.get('subscriberCount', 0)),
                        'video_count': int(stats.get('videoCount', 0))
                    })
            
            return channels
            
        except Exception as e:
            raise Exception(f"Failed to search channels: {str(e)}")
    
    async def get_playlist_videos(
        self, 
        playlist_id: str, 
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """Get videos from a specific playlist"""
        if not self.youtube:
            raise Exception("YouTube API key not configured")
        
        try:
            response = self.youtube.playlistItems().list(
                part='snippet',
                playlistId=playlist_id,
                maxResults=max_results
            ).execute()
            
            videos = []
            for item in response['items']:
                video_id = item['snippet']['resourceId']['videoId']
                snippet = item['snippet']
                
                videos.append({
                    'id': video_id,
                    'title': snippet['title'],
                    'description': snippet['description'][:200] + '...' if len(snippet['description']) > 200 else snippet['description'],
                    'channel_title': snippet['channelTitle'],
                    'published_at': snippet['publishedAt'],
                    'thumbnail_url': snippet['thumbnails']['high']['url'],
                    'url': f"https://www.youtube.com/watch?v={video_id}",
                    'position': item['snippet']['position']
                })
            
            return videos
            
        except Exception as e:
            raise Exception(f"Failed to get playlist videos: {str(e)}")
