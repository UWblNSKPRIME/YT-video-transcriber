"""Transcript extraction from YouTube videos, playlists, and channels."""

import re
import requests
import time
import random
from typing import Optional, List, Tuple

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

# Configuration for API calls
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds between retries
YT_API_MIN_DELAY = 10  # minimum delay between youtube-transcript-api calls
YT_API_MAX_DELAY = 22  # maximum delay between youtube-transcript-api calls

# Track last API call time for rate limiting
_last_transcript_call = 0


def get_transcript(video_id: str) -> Optional[Tuple[str, str]]:
    """
    Get transcript from YouTube video.

    Prioritizes manual subtitles in ru/uk/en, falls back to auto-generated.
    
    Returns:
        Tuple of (transcript_text, language_code) or None if failed
    """
    global _last_transcript_call
    
    # Add delay between transcript API calls to avoid rate limiting
    current_time = time.time()
    time_since_last_call = current_time - _last_transcript_call
    
    if _last_transcript_call > 0 and time_since_last_call < YT_API_MIN_DELAY:
        delay = random.uniform(YT_API_MIN_DELAY, YT_API_MAX_DELAY)
        print(f"Waiting {delay:.1f}s before next transcript request...")
        time.sleep(delay)
    
    _last_transcript_call = time.time()
    
    try:
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)
        
        # Preferred languages for original content
        preferred_langs = ["ru", "uk", "en"]
        
        transcript = None
        selected_lang = None
        
        # Try to find manual subtitles in preferred languages
        try:
            for lang in preferred_langs:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    if not transcript.is_generated:
                        selected_lang = lang
                        print(f"Using manual subtitles in '{lang}'")
                        break
                except:
                    continue
        except:
            pass
        
        # If no manual subtitles found, try auto-generated in preferred languages
        if transcript is None:
            try:
                for lang in preferred_langs:
                    try:
                        transcript = transcript_list.find_transcript([lang])
                        if transcript.is_generated:
                            selected_lang = lang
                            print(f"Using auto-generated subtitles in '{lang}'")
                            break
                    except:
                        continue
            except:
                pass
        
        # If still nothing, try to find any English translation
        if transcript is None:
            try:
                transcript = transcript_list.find_transcript(["en"])
                selected_lang = "en"
                print(f"Using translated subtitles in 'en'")
            except:
                pass
        
        # Last resort: take the first available transcript
        if transcript is None:
            transcript = next(iter(transcript_list))
            selected_lang = transcript.language_code
            print(f"Using first available subtitles in '{selected_lang}'")
        
        fetched_data = transcript.fetch()
        
        # Format transcript text
        formatter = TextFormatter()
        transcript_text = formatter.format_transcript(fetched_data)
        
        return (transcript_text, selected_lang)

    except Exception as e:
        print(f"Error fetching transcript: {e}")
        return None


def get_playlist_video_ids(playlist_id: str) -> List[str]:
    """
    Get all video IDs from a YouTube playlist.
    
    Args:
        playlist_id: YouTube playlist ID
        
    Returns:
        List of video IDs
    """
    video_ids = []
    
    for attempt in range(MAX_RETRIES):
        try:
            # YouTube playlist URL format
            url = f"https://www.youtube.com/playlist?list={playlist_id}"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                # Extract video IDs from the page
                # Pattern for video IDs in playlist page
                pattern = r'"videoId":"([a-zA-Z0-9_-]{11})"'
                matches = re.findall(pattern, response.text)
                video_ids = list(dict.fromkeys(matches))  # Remove duplicates, preserve order
                break
            elif response.status_code == 429:  # Rate limited
                if attempt < MAX_RETRIES - 1:
                    print(f"Rate limited, retrying in {RETRY_DELAY} seconds...")
                    time.sleep(RETRY_DELAY)
                    continue
        
        except requests.Timeout:
            print(f"Request timeout (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
        except Exception as e:
            print(f"Error fetching playlist: {e}")
            break
    
    return video_ids


def get_channel_video_ids(channel_url: str) -> List[str]:
    """
    Get all video IDs from a YouTube channel.
    
    Args:
        channel_url: YouTube channel URL or identifier
        
    Returns:
        List of video IDs
    """
    video_ids = []
    
    for attempt in range(MAX_RETRIES):
        try:
            # Construct channel videos URL
            if channel_url.startswith("@"):
                url = f"https://www.youtube.com/{channel_url}/videos"
            elif channel_url.startswith("channel/"):
                url = f"https://www.youtube.com/{channel_url}/videos"
            elif channel_url.startswith("c/"):
                url = f"https://www.youtube.com/{channel_url}/videos"
            elif channel_url.startswith("user/"):
                url = f"https://www.youtube.com/{channel_url}/videos"
            else:
                url = f"https://www.youtube.com/channel/{channel_url}/videos"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                # Extract video IDs from the channel videos page
                pattern = r'"videoId":"([a-zA-Z0-9_-]{11})"'
                matches = re.findall(pattern, response.text)
                video_ids = list(dict.fromkeys(matches))[:50]  # Limit to 50 videos
                break
            elif response.status_code == 429:  # Rate limited
                if attempt < MAX_RETRIES - 1:
                    print(f"Rate limited, retrying in {RETRY_DELAY} seconds...")
                    time.sleep(RETRY_DELAY)
                    continue
        
        except requests.Timeout:
            print(f"Request timeout (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
        except Exception as e:
            print(f"Error fetching channel: {e}")
            break
    
    return video_ids
