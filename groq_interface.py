"""
Groq API Interface
Handles communication with Groq API
"""

from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
import json

def get_groq_response(prompt, data_input=None):
    """
    Get response from Groq API
    
    Args:
        prompt: User's message/prompt
        data_input: Optional structured data (JSON, CSV, etc.)
    
    Returns:
        dict with response and metadata
    """
    if not GROQ_API_KEY or GROQ_API_KEY == "GROQ_API_KEY" or len(GROQ_API_KEY) < 10:
        return {
            "response": "⚠️ Groq API key not configured. Please set GROQ_API_KEY in .env file.",
            "error": "API key missing",
            "metadata": {}
        }
    
    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        # Build the prompt
        full_prompt = prompt
        if data_input:
            full_prompt += f"\n\nAdditional data provided:\n{data_input}"
        
        # Call Groq API
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Provide clear, detailed, and useful responses."
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            temperature=0.7,
            max_tokens=4096
        )
        
        response_text = response.choices[0].message.content
        
        # Extract metadata
        metadata = {
            "model": GROQ_MODEL,
            "tokens_used": response.usage.total_tokens if hasattr(response, 'usage') else None,
            "prompt_tokens": response.usage.prompt_tokens if hasattr(response, 'usage') else None,
            "completion_tokens": response.usage.completion_tokens if hasattr(response, 'usage') else None,
            "finish_reason": response.choices[0].finish_reason if hasattr(response.choices[0], 'finish_reason') else None
        }
        
        return {
            "response": response_text,
            "metadata": metadata,
            "success": True
        }
        
    except Exception as e:
        error_msg = str(e)
        
        # Check if it's a model decommissioned error
        if "decommissioned" in error_msg.lower() or "model" in error_msg.lower():
            return {
                "response": f"⚠️ Model Error: The model '{GROQ_MODEL}' is not available.\n\nPlease update GROQ_MODEL in your .env file to a valid model.\n\nAvailable models:\n- llama-3.3-70b-versatile (recommended)\n- llama-3.1-8b-instant\n- mixtral-8x7b-32768\n- gemma-7b-it",
                "error": error_msg,
                "metadata": {"suggested_model": "llama-3.3-70b-versatile"},
                "success": False
            }
        
        return {
            "response": f"⚠️ Error getting response from Groq: {error_msg}",
            "error": error_msg,
            "metadata": {},
            "success": False
        }

def extract_structured_data(response_text):
    """
    Try to extract structured data from response
    Returns list of dictionaries or None
    """
    try:
        # Try to find JSON in response
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        if start >= 0 and end > start:
            return json.loads(response_text[start:end])
    except:
        pass
    
    # Try to extract list items
    lines = response_text.split('\n')
    items = []
    for line in lines:
        line = line.strip()
        if line and (line.startswith('-') or line.startswith('•') or (line[0].isdigit() and '.' in line[:3])):
            item = line.lstrip('- •0123456789. ').strip()
            if item:
                items.append({"item": item})
    
    return items if items else None

