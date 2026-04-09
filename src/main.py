"""Main CLI interface for YouTube Video Digest Tool."""
import os
import sys
from dotenv import load_dotenv
from parser import extract_video_id, extract_playlist_id, extract_channel_id, get_url_type
from transcript import get_transcript, get_playlist_video_ids, get_channel_video_ids
from processor import process_transcript
from exporter import export_processed_text
from models import get_all_models
from config import load_config, save_config, get_api_key_for_provider
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align

console = Console()

APP_VERSION = "v1.0.0"

# Global config
config = {}
recent_videos = []


def load_ansi_art():
    """Load ANSI art from Art.ans file."""
    try:
        art_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Art.ans")
        with open(art_path, 'r', encoding='utf-8') as f:
            # Read the raw ANSI art - it contains escape sequences
            return f.read()
    except:
        return ""


def check_api_status(api_key: str) -> str:
    """Check if API key is configured and not empty."""
    if not api_key or api_key.strip() == "":
        return "Not configured"
    return "Connected"


def show_dashboard():
    """Display the main dashboard with two columns."""
    console.clear()
    
    # Get terminal size for responsive layout
    width = console.width
    height = console.height
    
    # App name in a box at top
    title_panel = Panel(
        Align.center(Text(f"Video Digest CLI {APP_VERSION}", style="bold magenta")),
        border_style="magenta",
        style="on black",
        padding=(0, 2)
    )
    console.print(title_panel, style="on black")
    console.print()
    
    # Load ANSI art - print it directly to preserve escape codes
    ansi_art = load_ansi_art()
    
    # Create main layout table with 3 columns
    table = Table.grid(expand=True, padding=(0, 2))
    table.add_column(justify="left", ratio=1, no_wrap=False)
    table.add_column(justify="left", width=1)  # Vertical line column
    table.add_column(justify="left", ratio=1)
    
    # Left column content - ANSI art and model info
    left_content = Text()
    
    # Display ANSI art - use from_ansi to properly render escape codes
    if ansi_art:
        left_content = Text.from_ansi(ansi_art)
        left_content.append("\n\n")
    
    # Add model info at bottom
    left_content.append(f"Model: {config['model_id']}\n", style="magenta")
    
    # Get current provider from model
    models = get_all_models()
    current_provider = "OpenAI"
    for model in models:
        if model['model_id'] == config['model_id']:
            current_provider = model['provider']
            break
    
    api_key = get_api_key_for_provider(config, current_provider)
    api_status = check_api_status(api_key)
    status_style = "magenta" if api_key and api_key.strip() else "bright_red"
    left_content.append(f"API Status: {api_status}", style=status_style)
    
    # Vertical line separator - calculate height dynamically
    vertical_line = Text()
    # Count lines needed based on content
    left_lines = len(left_content.plain.split('\n'))
    for _ in range(max(left_lines, 15)):
        vertical_line.append("│\n", style="magenta")
    
    # Right column content - Commands and activity
    right_content = Text()
    right_content.append("Quick Commands\n", style="bold magenta")
    right_content.append("1. Process new video\n", style="bright_magenta")
    right_content.append("2. Configure model\n", style="bright_magenta")
    right_content.append("3. Configure API keys\n", style="bright_magenta")
    right_content.append("4. Exit\n\n", style="bright_magenta")
    
    right_content.append("Recent Activity\n", style="bold magenta")
    if recent_videos:
        for i, video in enumerate(recent_videos[-5:], 1):
            right_content.append(f"{i}. {video}\n", style="dim white")
    else:
        right_content.append("No videos processed yet\n", style="dim white")
    
    # Calculate spacing to push output directory to bottom
    right_lines = len(right_content.plain.split('\n'))
    spacing_needed = max(0, left_lines - right_lines - 3)
    right_content.append("\n" * spacing_needed)
    
    # Add output directory at bottom right
    right_content.append("\nOutput Directory\n", style="magenta")
    right_content.append(".\\output", style="dim white")
    
    table.add_row(left_content, vertical_line, right_content)
    
    # Create panel with midnight theme (purple border)
    panel = Panel(
        table,
        border_style="magenta",
        padding=(1, 2),
        style="on black"
    )
    
    console.print(panel, style="on black")


def print_status(message: str, status: str = "info"):
    """Print status message with icon."""
    icons = {
        "success": "✓",
        "error": "✗",
        "warning": "⚠",
        "info": "→"
    }
    colors = {
        "success": "magenta",
        "error": "bright_red",
        "warning": "bright_yellow",
        "info": "bright_magenta"
    }
    
    icon = icons.get(status, "→")
    color = colors.get(status, "white")
    
    console.print(f"{icon} {message}", style=color)


def configure_model():
    """Configure model selection."""
    console.clear()
    console.print("\n[bold magenta]Model Configuration[/bold magenta]\n", style="on black")
    
    models = get_all_models()
    
    # Display models grouped by provider
    console.print("[magenta]Available Models:[/magenta]\n", style="on black")
    
    for i, model in enumerate(models, 1):
        console.print(f"[bright_magenta]{i}.[/bright_magenta] {model['name']} ({model['provider']})", style="on black")
    
    console.print(f"\n[bright_magenta]Current:[/bright_magenta] {config['model_id']}", style="on black")
    
    choice = console.input("\n[bright_magenta]→[/bright_magenta] Select model number (or press Enter to keep current): ").strip()
    
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(models):
            config['model_id'] = models[idx]['model_id']
            config['model_base_url'] = models[idx]['base_url']
            save_config(config)
            console.print(f"\n[magenta]✓[/magenta] Model set to: {models[idx]['name']}", style="on black")
        else:
            console.print("\n[bright_red]✗[/bright_red] Invalid selection", style="on black")
    
    input("\nPress Enter to continue...")


def configure_api_keys():
    """Configure API keys for different providers."""
    console.clear()
    console.print("\n[bold magenta]API Key Configuration[/bold magenta]\n", style="on black")
    
    providers = {
        "1": ("OpenAI", "openai"),
        "2": ("Google AI", "google"),
        "3": ("OpenRouter", "openrouter"),
        "4": ("Omni Router", "omnirouter"),
        "5": ("Hugging Face", "huggingface"),
        "6": ("Together AI", "together"),
        "7": ("Groq", "groq")
    }
    
    console.print("[magenta]Select Provider:[/magenta]\n", style="on black")
    for key, (name, _) in providers.items():
        current_key = config['api_keys'].get(providers[key][1], "")
        status = "✓ Set" if current_key else "✗ Not set"
        console.print(f"[bright_magenta]{key}.[/bright_magenta] {name} [{status}]", style="on black")
    
    console.print("[bright_magenta]8.[/bright_magenta] Back to menu", style="on black")
    
    choice = console.input("\n[bright_magenta]→[/bright_magenta] Select provider: ").strip()
    
    if choice in providers:
        provider_name, provider_key = providers[choice]
        console.print(f"\n[magenta]Configuring {provider_name}[/magenta]", style="on black")
        
        current = config['api_keys'].get(provider_key, "")
        if current:
            console.print(f"Current key: {current[:10]}...{current[-4:]}", style="dim white")
        
        new_key = console.input("\n[bright_magenta]→[/bright_magenta] Enter API key (or press Enter to keep current): ").strip()
        
        if new_key:
            config['api_keys'][provider_key] = new_key
            save_config(config)
            console.print(f"\n[magenta]✓[/magenta] API key saved for {provider_name}", style="on black")
    
    input("\nPress Enter to continue...")


def process_video():
    """Process a YouTube video, playlist, or channel."""
    console.print("\n" + "─" * 70, style="bright_black")
    
    # Get current provider and API key
    models = get_all_models()
    current_provider = "OpenAI"
    for model in models:
        if model['model_id'] == config['model_id']:
            current_provider = model['provider']
            break
    
    api_key = get_api_key_for_provider(config, current_provider)
    
    if not api_key or api_key.strip() == "":
        print_status(f"API key not configured for {current_provider}", "error")
        console.print("  Please configure API key in option 3", style="dim white")
        return
    
    # Get YouTube URL from user
    url = console.input("\n[bright_magenta]→[/bright_magenta] Enter YouTube video/playlist/channel URL: ").strip()
    
    if not url:
        print_status("URL cannot be empty", "error")
        return
    
    # Determine URL type
    url_type, identifier = get_url_type(url)
    
    if url_type == "unknown":
        print_status("Invalid YouTube URL format", "error")
        console.print("  Supported formats:", style="dim white")
        console.print("  - https://www.youtube.com/watch?v=VIDEO_ID", style="dim white")
        console.print("  - https://youtu.be/VIDEO_ID", style="dim white")
        console.print("  - https://www.youtube.com/playlist?list=PLAYLIST_ID", style="dim white")
        console.print("  - https://www.youtube.com/@channel_name", style="dim white")
        return
    
    # Collect video IDs
    video_ids = []
    
    if url_type == "video":
        video_ids = [identifier]
        print_status(f"Processing single video: {identifier}", "info")
    elif url_type == "playlist":
        print_status(f"Fetching playlist: {identifier}", "info")
        video_ids = get_playlist_video_ids(identifier)
        print_status(f"Found {len(video_ids)} videos in playlist", "success")
    elif url_type == "channel":
        print_status(f"Fetching channel: {identifier}", "info")
        video_ids = get_channel_video_ids(identifier)
        print_status(f"Found {len(video_ids)} videos in channel", "success")
    
    if not video_ids:
        print_status("No videos found", "error")
        return
    
    # Process each video with delay between requests
    import time
    processed_count = 0
    failed_count = 0
    
    for i, video_id in enumerate(video_ids, 1):
        console.print(f"\n[magenta]Processing video {i}/{len(video_ids)}: {video_id}[/magenta]", style="on black")
        
        # Add delay between videos to avoid rate limiting (except for first video)
        if i > 1:
            delay = 2
            console.print(f"[dim white]Waiting {delay}s to avoid rate limiting...[/dim white]", style="on black")
            time.sleep(delay)
        
        # Get transcript
        transcript_result = get_transcript(video_id)
        
        if not transcript_result:
            print_status(f"No transcript available for {video_id}", "warning")
            failed_count += 1
            continue
        
        transcript_text, transcript_lang = transcript_result
        print_status(f"Transcript language: {transcript_lang}", "info")
        
        # Process with LLM
        cleaned_content = process_transcript(transcript_text, api_key, config['model_id'], config['model_base_url'], current_provider, transcript_lang)
        
        if not cleaned_content:
            print_status(f"Failed to process {video_id}", "error")
            failed_count += 1
            continue
        
        # Export
        video_title = f"YouTube_Video_{video_id}"
        txt_path = export_processed_text(cleaned_content, video_title)
        print_status(f"Saved: {txt_path}", "success")
        
        processed_count += 1
        recent_videos.append(video_title[:50])
    
    console.print("\n" + "─" * 70, style="bright_black")
    console.print(f"  [magenta]✓[/magenta] Processing complete! Processed: {processed_count}, Failed: {failed_count}")
    console.print("─" * 70, style="bright_black")


def main():
    """Main application entry point."""
    global config
    
    # Load configuration
    config = load_config()
    
    # Load environment variables
    load_dotenv()
    
    # Map .env keys to config keys
    env_to_config = {
        "OPENAI_API_KEY": "openai",
        "GOOGLE_API_KEY": "google",
        "OPENROUTER_API_KEY": "openrouter",
        "OMNIROUTER_API_KEY": "omnirouter",
        "HUGGINGFACE_API_KEY": "huggingface",
        "TOGETHER_API_KEY": "together",
        "GROQ_API_KEY": "groq"
    }
    
    # Load API keys from .env if not set in config
    for env_key, config_key in env_to_config.items():
        env_value = os.getenv(env_key)
        if env_value and not config['api_keys'].get(config_key):
            config['api_keys'][config_key] = env_value
    
    # Save updated config if we added any .env keys
    if any(os.getenv(k) for k in env_to_config.keys()):
        save_config(config)
    
    while True:
        show_dashboard()
        
        choice = console.input("\n[bright_magenta]→[/bright_magenta] Select option (1-4): ").strip()
        
        if choice == "1":
            try:
                process_video()
            except Exception as e:
                print_status(f"Unexpected error: {e}", "error")
        elif choice == "2":
            configure_model()
        elif choice == "3":
            configure_api_keys()
        elif choice == "4":
            sys.exit(0)
        else:
            print_status("Invalid option. Please select 1-4.", "error")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n", style="on black")
        sys.exit(0)
