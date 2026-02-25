import os
import json
import re
import httpx
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", "..", "myphonicsbooks", ".env")
load_dotenv(env_path)

def extract_json_from_response(text: str) -> dict:
    """Extracts JSON from an LLM response, handling markdown blocks if present."""
    match = re.search(r'```json\n(.*?)\n```', text, re.DOTALL)
    if match:
        text = match.group(1)
    
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from Claude response: {e}\n\nResponse was:\n{text}")

def generate_story_content(template_data: dict, level_config: dict, tricky_words: list, 
                          personalisation: dict, location_context: dict) -> dict:
    """
    Calls the Claude API (via raw HTTPX) to generate the story text, comprehension questions, 
    writing worksheet, and word lists, strictly enforcing phonics constraints.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is not set.")
        
    level_name = level_config.get("name", "Unknown Level")
    allowed_graphemes = level_config.get("cumulative_graphemes", level_config.get("graphemes", []))
    words_per_sentence = level_config.get("words_per_sentence", "4-6")
    sentences_per_page = level_config.get("sentences_per_page", "2-3")
    
    system_prompt = f"""You are writing a '{level_name}' phonics reading book for a child called {personalisation.get('child_name')}.

ABSOLUTE RULE: Every word you write in the story MUST be decodable using ONLY these graphemes: 
{', '.join(allowed_graphemes)}
OR be one of these tricky words:
{', '.join(tricky_words)}

There are NO exceptions. If you cannot write a sentence within these constraints, rewrite it until you can.
DO NOT use graphemes the child hasn't learned yet (e.g., if 'ay' is not in the list, you cannot use words like 'play').

STORY TEMPLATE SCENES:
{json.dumps(template_data.get('scenes', []), indent=2)}

PERSONALISATION:
- Child's name: {personalisation.get('child_name')}
- Friend's name: {personalisation.get('friend_name', 'Sam')}
- Interest: {personalisation.get('interest')} 
- Location: {personalisation.get('location')}

LOCATION CONTEXT (Use 2-3 details naturally):
{json.dumps(location_context, indent=2)}

SENTENCE RULES:
- {words_per_sentence} words per sentence
- {sentences_per_page} sentences per page
- Exactly 8 pages of story (Scene 1 to Scene 8)

Generate the story text, reading questions, writing worksheet, and lists of words used. 
You must ONLY output valid JSON strictly matching the structure below. Do not output any other text.
"""
    
    expected_output_format = """
{
  "pages": [
    {
      "page_number": 4, 
      "text": "The dog ran to the mat.", 
      "illustration_brief": "[Child Name] looking at a dog on a mat."
    }
  ],
  "comprehension_questions": {
    "retrieval": "What did the dog do?",
    "inference": "How did the dog feel?",
    "vocabulary": "What does 'mat' mean?",
    "prediction": "What will the dog do next?"
  },
  "writing_worksheet": {
    "instruction": "Trace and write:",
    "items": ["s", "a", "t", "p"]
  },
  "decodable_words_used": ["dog", "ran", "mat"],
  "tricky_words_used": ["the", "to"]
}
"""

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    
    payload = {
        "model": "claude-3-haiku-20240307",
        "max_tokens": 4000,
        "temperature": 0.4,
        "system": system_prompt,
        "messages": [
            {
                "role": "user", 
                "content": f"Please generate the book content for {personalisation.get('child_name')} following the exact JSON schema:\n{expected_output_format}"
            }
        ]
    }

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
            
            if response.status_code != 200:
                raise ValueError(f"HTTP {response.status_code}: {response.text}")
                
            data = response.json()
            raw_text = data["content"][0]["text"]
            return extract_json_from_response(raw_text)
            
    except httpx.TimeoutException:
        raise ValueError("The Anthropic API request timed out after 30 seconds.")
    except Exception as e:
        raise ValueError(f"Failed to call Anthropic API: {str(e)}")

if __name__ == "__main__":
    # Simple CLI test wrapper could go here
    pass
