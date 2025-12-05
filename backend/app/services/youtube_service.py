"""
YouTube service for extracting transcripts and metadata.
"""

from typing import Optional, Dict
from youtube_transcript_api import YouTubeTranscriptApi
import re

from app.core.logging_config import logger


class YouTubeService:
    """Service for YouTube video operations."""
    
    def extract_video_id(self, youtube_url: str) -> Optional[str]:
        """
        Extract video ID from various YouTube URL formats.
        
        Args:
            youtube_url: YouTube video URL
            
        Returns:
            Video ID or None if not found
        """
        
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, youtube_url)
            if match:
                return match.group(1)
        
        return None
    
    async def get_transcript(
        self, 
        youtube_url: str, 
        language: str = "en"
    ) -> Optional[str]:
        """
        Get transcript for a YouTube video.
        
        Args:
            youtube_url: YouTube video URL
            language: Preferred transcript language
            
        Returns:
            Full transcript text or None if not available
        """
        
        video_id = self.extract_video_id(youtube_url)
        
        if not video_id:
            logger.error(f"Could not extract video ID from URL: {youtube_url}")
            return None
        
        try:
            # Try to get transcript in specified language
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            
            try:
                transcript = transcript_list.find_transcript([language])
            except:
                # Fall back to any available transcript
                transcript = transcript_list.find_manually_created_transcript(['en'])
            
            # Get full transcript
            transcript_data = transcript.fetch()
            
            # Combine all text
            full_text = " ".join([entry['text'] for entry in transcript_data])
            
            logger.info(f"Retrieved transcript for video {video_id} ({len(full_text)} chars)")
            
            return full_text
            
        except Exception as e:
            logger.error(f"Error fetching transcript for {video_id}: {e}")
            return None
    
    async def get_video_metadata(self, youtube_url: str) -> Dict:
        """
        Get metadata about the video.
        (Note: This is a stub - would require YouTube Data API for full metadata)
        
        Args:
            youtube_url: YouTube video URL
            
        Returns:
            Dictionary with available metadata
        """
        
        video_id = self.extract_video_id(youtube_url)
        
        if not video_id:
            return {}
        
        # TODO: Implement using YouTube Data API
        # For now, return basic info
        return {
            "video_id": video_id,
            "url": youtube_url
        }


# Global YouTube service instance
youtube_service = YouTubeService()
