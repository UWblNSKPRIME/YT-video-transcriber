"""File export functionality for Markdown and CSV formats."""
import os
from typing import List, Dict, Optional
from datetime import datetime


def export_markdown(content: str, video_title: str, output_dir: str = "output") -> str:
    """
    Export content to Markdown file for Obsidian.
    
    Args:
        content: Cleaned transcript content
        video_title: Title of the video
        output_dir: Output directory path
        
    Returns:
        Path to created file
    """
    # Create timestamped folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_folder = os.path.join(output_dir, f"{timestamp}_{sanitize_filename(video_title)[:50]}")
    os.makedirs(video_folder, exist_ok=True)
    
    # Sanitize filename
    safe_title = sanitize_filename(video_title)
    
    filename = f"{safe_title}.md"
    filepath = os.path.join(video_folder, filename)
    
    # Format content with title
    markdown_content = f"# {video_title}\n\n{content}"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    return filepath


def export_anki_csv(cards: List[Dict[str, str]], video_title: str, output_dir: str = "output") -> Optional[str]:
    """
    Export Anki flashcards to CSV file.
    
    Args:
        cards: List of question-answer pairs
        video_title: Title of the video
        output_dir: Output directory path
        
    Returns:
        Path to created file or None if no cards
    """
    if not cards:
        return None
    
    # Create timestamped folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_folder = os.path.join(output_dir, f"{timestamp}_{sanitize_filename(video_title)[:50]}")
    os.makedirs(video_folder, exist_ok=True)
    
    # Sanitize filename
    safe_title = sanitize_filename(video_title)
    
    filename = f"{safe_title}_anki.csv"
    filepath = os.path.join(video_folder, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        for card in cards:
            question = card['question'].replace(';', ',')
            answer = card['answer'].replace(';', ',')
            f.write(f"{question};{answer}\n")
    
    return filepath


def export_processed_text(content: str, video_title: str, output_dir: str = "output") -> str:
    """
    Export processed AI response to text file.
    
    Args:
        content: Processed content from AI
        video_title: Title of the video
        output_dir: Output directory path
        
    Returns:
        Path to created file
    """
    # Create timestamped folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_folder = os.path.join(output_dir, f"{timestamp}_{sanitize_filename(video_title)[:50]}")
    os.makedirs(video_folder, exist_ok=True)
    
    # Sanitize filename
    safe_title = sanitize_filename(video_title)
    
    filename = f"{safe_title}_processed.txt"
    filepath = os.path.join(video_folder, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing invalid characters."""
    safe = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).strip()
    return safe[:100]  # Limit length
