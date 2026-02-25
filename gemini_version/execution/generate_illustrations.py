import os
import time
from pathlib import Path
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", "..", "myphonicsbooks", ".env")
load_dotenv(env_path)

# Note: In a true production environment, we'd use the official Google GenAI SDK
# for the Imagen 3 API, or the OpenAI SDK for DALL-E 3.
# This script implements the conceptual logic defined in the directives
# using a mock approach, as image generation APIs have specific setup requirements
# and costs, and require actual API keys with billing enabled for Image generation.

import httpx
import base64

def _call_gemini_api(api_key: str, prompt: str, filepath: Path) -> bool:
    """Call Google Imagen 3 API to generate the image."""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key={api_key}"
        
        payload = {
            "instances": [{"prompt": f"Generate an illustration for a children's book. {prompt}"}],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": "4:3",
                "safetyFilterLevel": "block_few",
                "personGeneration": "allow_all"
            }
        }
        
        with httpx.Client(timeout=120.0) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "predictions" in data and data["predictions"]:
                for prediction in data["predictions"]:
                    if "bytesBase64Encoded" in prediction:
                        image_data = base64.b64decode(prediction["bytesBase64Encoded"])
                        with open(filepath, "wb") as f:
                            f.write(image_data)
                        return True
                        
    except Exception as e:
        print(f"Gemini API error: {str(e)}")
        
    return False

def generate_illustrations(character_description: str, scene_briefs: list, output_dir: str) -> list:
    """
    Calls Gemini API to generate 9 consistent illustrations 
    (1 cover + 8 story pages) sequentially.
    """
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_GEMINI_API_KEY")
    if not api_key:
        print("WARNING: GEMINI_API_KEY not set. Images will not be generated.")
        return []
        
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    generated_images = []
    
    print(f"Initializing image generation session...")
    
    # Generate Cover
    print("Generating: Cover Illustration")
    cover_path = out_path / "cover.png"
    cover_prompt = f"""
    SUBJECT: {character_description}
    - The child should be the clear focus, shown from mid-body or full-body
    - Character should appear happy and welcoming
    
    Make it feel special and magical. Minimal abstract facial features.
    """
    
    if _call_gemini_api(api_key, cover_prompt, cover_path):
        generated_images.append(str(cover_path))
    else:
        _mock_generate_image("Cover: Character looking excited", cover_path)
        generated_images.append(str(cover_path))
    
    # Generate Scenes
    for i, brief in enumerate(scene_briefs):
        print(f"Generating: Scene {i+1} Illustration")
        scene_path = out_path / f"scene_{i+1}.png"
        
        scene_prompt = f"""
        SCENE: {brief}
        MAIN CHARACTER: {character_description}
        - Character must look CONSISTENT
        - Minimal abstract facial features, dot eyes or slits. NO detailed realistic eyes.
        - Simple background that supports but doesn't overwhelm the scene
        - Clean lines, soft colours
        """
        
        if _call_gemini_api(api_key, scene_prompt, scene_path):
            generated_images.append(str(scene_path))
        else:
            _mock_generate_image(brief, scene_path)
            generated_images.append(str(scene_path))
            
        time.sleep(2) # Prevent rate limiting
        
    print("Image generation complete.")
    return generated_images

def _mock_generate_image(prompt: str, filepath: Path):
    """Fallback mock image if API call fails."""
    try:
        from PIL import Image, ImageDraw, ImageText
        img = Image.new('RGB', (800, 600), color=(240, 240, 240))
        d = ImageDraw.Draw(img)
        d.text((50, 300), f"API FAILED\n{prompt[:50]}...", fill=(200, 50, 50))
        img.save(filepath)
    except Exception:
        with open(filepath, 'wb') as f:
            f.write(b"")

if __name__ == "__main__":
    pass
