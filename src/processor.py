"""LLM processing for transcript cleaning."""
import os
import json
from openai import OpenAI
from typing import Optional, List, Dict

# Configuration for API calls
API_TIMEOUT = 120  # seconds for LLM API calls
REQUEST_TIMEOUT = 60  # seconds for HTTP requests

SYSTEM_PROMPT_EN = """You are a technical editor. Remove advertisements, greetings, calls to subscribe, and repetitions from the text. Extract only unique facts and instructions. Format the output in Markdown."""

SYSTEM_PROMPT_RU = """Вы технический редактор. Удалите рекламу, приветствия, призывы подписаться и повторения из текста. Извлеките только уникальные факты и инструкции. Отформатируйте вывод в Markdown."""

SYSTEM_PROMPT_UK = """Ви технічний редактор. Видаліть рекламу, вітання, заклики підписатися та повторення з тексту. Витягніть лише унікальні факти та інструкції. Відформатуйте вивід у Markdown."""


def process_transcript(transcript: str, api_key: str, model_id: str = "gpt-4o-mini", base_url: Optional[str] = None, provider: str = "OpenAI", language: str = "en") -> Optional[str]:
    """
    Process transcript using LLM API to clean and format content.
    
    Args:
        transcript: Raw transcript text
        api_key: API key
        model_id: Model identifier
        base_url: Optional base URL for API endpoint
        provider: Provider name (OpenAI, Google AI, etc.)
        language: Language code (ru, uk, en) to determine output language
        
    Returns:
        Cleaned and formatted text in Markdown
    """
    try:
        # Select system prompt based on language
        if language == "ru":
            system_prompt = SYSTEM_PROMPT_RU
        elif language == "uk":
            system_prompt = SYSTEM_PROMPT_UK
        else:
            system_prompt = SYSTEM_PROMPT_EN
        
        if provider == "Google AI":
            return process_google_ai(transcript, api_key, model_id, system_prompt)
        
        client_kwargs = {"api_key": api_key, "timeout": API_TIMEOUT}
        if base_url:
            client_kwargs["base_url"] = base_url
        
        client = OpenAI(**client_kwargs)
        
        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": transcript}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        print(f"Error processing transcript: {e}")
        return None


def process_google_ai(transcript: str, api_key: str, model_id: str, system_prompt: str = None) -> Optional[str]:
    """
    Process transcript using Google AI (Gemini) API.
    
    Args:
        transcript: Raw transcript text
        api_key: Google AI API key
        model_id: Model identifier (e.g., gemini-2.0-flash)
        system_prompt: System prompt to use (defaults to English)
        
    Returns:
        Cleaned and formatted text
    """
    if system_prompt is None:
        system_prompt = SYSTEM_PROMPT_EN
    try:
        import requests
        
        # Map model_id to actual model name
        model_map = {
            "gemini-2.0-flash": "gemini-2.0-flash",
            "gemini-2.0-flash-lite": "gemini-2.0-flash-lite",
            "gemini-1.5-pro": "gemini-1.5-pro",
            "gemini-1.5-flash": "gemini-1.5-flash",
        }
        model_name = model_map.get(model_id, model_id)
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        
        headers = {"Content-Type": "application/json"}
        
        data = {
            "contents": [
                {
                    "parts": [
                        {"text": system_prompt + "\n\n" + transcript}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 8192,
            }
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=REQUEST_TIMEOUT)
        
        if response.status_code == 200:
            result = response.json()
            if "candidates" in result and result["candidates"]:
                return result["candidates"][0]["content"]["parts"][0]["text"]
        
        print(f"Google AI API error: {response.status_code} - {response.text}")
        return None
        
    except Exception as e:
        print(f"Error processing with Google AI: {e}")
        return None


def generate_anki_cards(cleaned_text: str, api_key: str, model_id: str = "gpt-4o-mini", base_url: Optional[str] = None) -> Optional[List[Dict[str, str]]]:
    """
    Generate Anki flashcards from cleaned text.
    
    Args:
        cleaned_text: Cleaned transcript text
        api_key: API key
        model_id: Model identifier
        base_url: Optional base URL for API endpoint
        
    Returns:
        List of question-answer pairs
    """
    try:
        client_kwargs = {"api_key": api_key, "timeout": API_TIMEOUT}
        if base_url:
            client_kwargs["base_url"] = base_url
        
        client = OpenAI(**client_kwargs)
        
        prompt = """Based on the following text, generate question-answer pairs for Anki flashcards. 
Extract key concepts and facts. Format each pair as:
Question: [question text]
Answer: [answer text]

Text:
""" + cleaned_text
        
        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": "You are a flashcard creator. Generate clear, concise question-answer pairs."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        # Parse response into Q&A pairs
        content = response.choices[0].message.content
        cards = []
        
        lines = content.split('\n')
        current_question = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('Question:'):
                current_question = line.replace('Question:', '').strip()
            elif line.startswith('Answer:') and current_question:
                answer = line.replace('Answer:', '').strip()
                cards.append({'question': current_question, 'answer': answer})
                current_question = None
        
        return cards if cards else None
        
    except Exception as e:
        print(f"Error generating Anki cards: {e}")
        return None
