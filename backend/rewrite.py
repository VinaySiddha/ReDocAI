# backend/rewrite_utils.py
import os
import requests
import json

def rewrite_block(original_text: str, role: str = "paragraph", prev_heading: str = None, new_topic: str = "", style_guide: str = ""):
    """
    Rewrite text using Ollama local model, fallback to Gemini, then simple transformation.
    """
    if not original_text.strip():
        return original_text
    
    # Try Ollama first (local model)
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3:8b")
    
    try:
        return rewrite_with_ollama(original_text, role, prev_heading, new_topic, style_guide, ollama_url, ollama_model)
    except Exception as e:
        print(f"Ollama rewrite failed: {e}")
        
        # Try Gemini as fallback
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            try:
                return rewrite_with_gemini(original_text, role, prev_heading, new_topic, style_guide, gemini_key)
            except Exception as e2:
                print(f"Gemini rewrite failed: {e2}")
        
        return rewrite_simple_fallback(original_text, role, new_topic)

def rewrite_with_ollama(text: str, role: str, prev_heading: str, new_topic: str, style_guide: str, ollama_url: str, model: str):
    """Use Ollama local model to rewrite the text"""
    
    # Set up the prompt based on role and context
    if role == "heading":
        prompt = f"""Rewrite this heading to be about "{new_topic}":

Original: {text}

Make it engaging and clear. Return only the rewritten heading without any explanations."""
    else:
        context = f"Previous heading: {prev_heading}" if prev_heading else ""
        prompt = f"""Rewrite this text to be about "{new_topic}":

Original text: {text}
{context}
Style guide: {style_guide}

Make it informative, engaging, and well-structured. Return only the rewritten content without any explanations or meta-commentary."""
    
    # Make request to Ollama API
    response = requests.post(
        f"{ollama_url}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 300
            }
        },
        timeout=10  # Reduced timeout - fail faster to use Gemini fallback
    )
    
    if response.status_code == 200:
        result = response.json()
        return result["response"].strip()
    else:
        raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

def rewrite_with_gemini(text: str, role: str, prev_heading: str, new_topic: str, style_guide: str, api_key: str):
    """Use Google Gemini API to rewrite the text"""
    
    # Set up the prompt based on role and context
    if role == "heading":
        prompt = f"""Rewrite this heading to be about "{new_topic}":
Original: {text}
Make it engaging and clear. Return only the rewritten heading."""
    else:
        context = f"Previous heading: {prev_heading}" if prev_heading else ""
        prompt = f"""Rewrite this text to be about "{new_topic}":
Original text: {text}
{context}
Style guide: {style_guide}
Make it informative, engaging, and well-structured. Return only the rewritten content."""
    
    # Make request to Gemini API
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={api_key}",
        json={
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 300,
                "topP": 0.9
            }
        },
        timeout=15
    )
    
    if response.status_code == 200:
        result = response.json()
        content = result["candidates"][0]["content"]["parts"][0]["text"]
        return content.strip()
    else:
        raise Exception(f"Gemini API error: {response.status_code} - {response.text}")

def rewrite_simple_fallback(text: str, role: str, new_topic: str):
    """Simple fallback when AI is not available"""
    if role == "heading":
        return f"{new_topic}: {text}"
    else:
        return f"This section discusses {new_topic}. {text}"
