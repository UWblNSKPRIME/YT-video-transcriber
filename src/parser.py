"""URL parser for YouTube videos, playlists, and channels."""
import re
from typing import Optional, List, Tuple


def extract_video_id(url: str) -> Optional[str]:
    """
    Extract video ID from YouTube URL.
    
    Supports formats:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://youtube.com/watch?v=VIDEO_ID
    
    Args:
        url: YouTube video URL
        
    Returns:
        Video ID or None if not found
    """
    # Pattern for youtube.com/watch?v=...
    watch_pattern = r'(?:youtube\.com\/watch\?v=)([a-zA-Z0-9_-]{11})'
    # Pattern for youtu.be/...
    short_pattern = r'(?:youtu\.be\/)([a-zA-Z0-9_-]{11})'
    
    match = re.search(watch_pattern, url)
    if match:
        return match.group(1)
    
    match = re.search(short_pattern, url)
    if match:
        return match.group(1)
    
    return None


def extract_playlist_id(url: str) -> Optional[str]:
    """
    Extract playlist ID from YouTube URL.
    
    Supports formats:
    - https://www.youtube.com/playlist?list=PLAYLIST_ID
    - https://youtube.com/playlist?list=PLAYLIST_ID
    
    Args:
        url: YouTube playlist URL
        
    Returns:
        Playlist ID or None if not found
    """
    pattern = r'(?:youtube\.com\/playlist\?list=)([a-zA-Z0-9_-]+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    return None


def extract_channel_id(url: str) -> Optional[str]:
    """
    Extract channel ID from YouTube URL.
    
    Supports formats:
    - https://www.youtube.com/@username
    - https://www.youtube.com/channel/CHANNEL_ID
    - https://www.youtube.com/c/CHANNEL_NAME
    - https://www.youtube.com/user/USERNAME
    
    Args:
        url: YouTube channel URL
        
    Returns:
        Channel ID or username or None if not found
    """
    # Pattern for @username
    at_pattern = r'youtube\.com\/@([a-zA-Z0-9_-]+)'
    match = re.search(at_pattern, url)
    if match:
        return f"@{match.group(1)}"
    
    # Pattern for /channel/CHANNEL_ID
    channel_pattern = r'youtube\.com\/channel\/([a-zA-Z0-9_-]+)'
    match = re.search(channel_pattern, url)
    if match:
        return match.group(1)
    
    # Pattern for /c/CHANNEL_NAME
    c_pattern = r'youtube\.com\/c\/([a-zA-Z0-9_-]+)'
    match = re.search(c_pattern, url)
    if match:
        return f"c/{match.group(1)}"
    
    # Pattern for /user/USERNAME
    user_pattern = r'youtube\.com\/user\/([a-zA-Z0-9_-]+)'
    match = re.search(user_pattern, url)
    if match:
        return f"user/{match.group(1)}"
    
    return None


def get_url_type(url: str) -> Tuple[str, Optional[str]]:
    """
    Determine the type of YouTube URL and extract its identifier.
    
    Args:
        url: YouTube URL
        
    Returns:
        Tuple of (url_type, identifier) where url_type is 
        'video', 'playlist', 'channel', or 'unknown'
    """
    video_id = extract_video_id(url)
    if video_id:
        return ("video", video_id)
    
    playlist_id = extract_playlist_id(url)
    if playlist_id:
        return ("playlist", playlist_id)
    
    channel_id = extract_channel_id(url)
    if channel_id:
        return ("channel", channel_id)
    
    return ("unknown", None)
