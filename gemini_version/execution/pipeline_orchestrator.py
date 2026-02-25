import os
import json
import time
from pathlib import Path
import uuid
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", "..", "myphonicsbooks", ".env")
load_dotenv(env_path)

# Import our functional pipeline steps
from generate_story_text import generate_story_content
from validate_word_bank import validate_text, load_json
from generate_illustrations import generate_illustrations
from assemble_book import assemble_book

def run_pipeline(parent_input: dict, output_dir: str):
    """
    Coordinates the 7-step automated pipeline.
    Expects parent_input to contain:
    - child_name
    - friend_name
    - location
    - interest
    - level (int 1-6)
    - template_id (e.g., "lost_thing")
    """
    
    start_time = time.time()
    order_id = str(uuid.uuid4())[:8]
    work_dir = Path(output_dir) / order_id
    work_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"--- STARTING PIPELINE RUN: {order_id} ---")
    
    # ---------------------------------------------------------
    # STEP 1: LOAD CONTEXT & RESEARCH LOCATION
    # ---------------------------------------------------------
    print("STEP 1: Researching Location & Loading Data...")
    
    # For now, mocking the Perplexity response
    mock_location_context = {
        "location": parent_input.get("location", "the local park"),
        "outdoor_settings": ["the playground", "the grassy hill"],
        "weather": "bright and sunny",
        "animals": ["birds", "squirrels"]
    }
    
    base_data = Path("../data")
    level = parent_input['level']
    
    # Load Phonics Rules
    graphemes_data = load_json(base_data / "graphemes_by_level.json")
    tricky_data = load_json(base_data / "tricky_words_by_level.json")
    level_key = f"level_{level}"
    
    level_config = graphemes_data[level_key]
    tricky_list = tricky_data[level_key]["cumulative"]
    
    # Load Story Template
    template_id = parent_input["template_id"]
    template_data = load_json(base_data / "story_templates" / f"{template_id}.json")
    
    # Determine the lost item specific to interest if mapped
    interest = parent_input.get("interest", "").lower()
    interest_mappings = template_data.get("interest_mappings", {})
    if interest in interest_mappings:
        parent_input["lost_item"] = interest_mappings[interest]["LOST_ITEM"]
    else:
        parent_input["lost_item"] = "small toy"
        
    print(f"Loaded {template_data['template_name']} template at Level {level}")

    # ---------------------------------------------------------
    # STEP 2 & 3: STORY GENERATION + PHONICS VALIDATION
    # ---------------------------------------------------------
    print("\nSTEP 2 & 3: Claude Text Generation & Deterministic Quality Gate...")
    
    max_retries = 3
    story_json = None
    
    # Wait, skip making actual API calls if Claude API isn't set, just use a dummy
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("WARNING: No Anthropic Key. Using mock text generation data.")
        # MOCK DATA
        story_json = {
            "pages": [{"page_number": p+4, "text": f"Mock text for page {p+4} about {parent_input['child_name']}.", "illustration_brief": "A child in a park."} for p in range(8)],
            "comprehension_questions": {"retrieval": "Who?", "inference": "Why?", "vocabulary": "What?", "prediction": "Next?"},
            "writing_worksheet": {"instruction": "Trace:", "items": ["a","b","c"]},
            "decodable_words_used": ["mock", "text"],
            "tricky_words_used": ["the", "a"]
        }
    else:
        for attempt in range(max_retries):
            print(f"Generation attempt {attempt + 1}/{max_retries}...")
            
            try:
                story_json = generate_story_content(
                    template_data=template_data,
                    level_config=level_config,
                    tricky_words=tricky_list,
                    personalisation=parent_input,
                    location_context=mock_location_context
                )
                
                # Check Quality Gate
                all_text = " ".join([p["text"] for p in story_json["pages"]])
                violations = validate_text(all_text, level, data_dir="../data")
                
                if not violations:
                    print("-> Quality Gate PASSED. Zero phonics violations.")
                    break
                else:
                    print(f"-> Quality Gate FAILED. Violations found: {violations}")
                    if attempt == max_retries - 1:
                        print("CRITICAL: Failed to generate compliant text after max retries.")
                        # In production this might flag human review or degrade to a safe simpler fallback
            except Exception as e:
                print(f"Error during generation: {e}")
                if attempt == max_retries - 1:
                    raise
                    
    # Ensure story_json is populated
    if not story_json:
        raise RuntimeError("Failed to generate story content.")

    # ---------------------------------------------------------
    # STEP 4: ILLUSTRATION GENERATION
    # ---------------------------------------------------------
    print("\nSTEP 4: Gemini Illustration Generation...")
    
    # 1 cover + 8 pages is expected.
    # We will build 9 briefs.
    briefs = [f"Cover illustration for {template_data['template_name']}"]
    for page in story_json["pages"]:
        briefs.append(page.get("illustration_brief", "A scene from the story"))
        
    character_desc = f"{parent_input['child_name']}, wearing modern clothes."
    
    image_paths = generate_illustrations(
        character_description=character_desc,
        scene_briefs=briefs,
        output_dir=str(work_dir / "images")
    )

    # ---------------------------------------------------------
    # STEP 6: PDF ASSEMBLY
    # ---------------------------------------------------------
    print("\nSTEP 6: PDF Assembly Process...")
    
    # In production, graphemes array handles the chart injection logic
    all_sounds = level_config.get("cumulative_graphemes", level_config.get("graphemes", []))
    focus_sounds = level_config.get("new_graphemes", level_config.get("graphemes", []))
    
    book_content_map = {
        "title": template_data["template_name"],
        "child_name": parent_input["child_name"],
        "level": level,
        "level_colour": level_config.get("colour_code", "#E74C3C"),
        "level_sounds_str": level_config.get("name", ""),
        "all_level_sounds": all_sounds,
        "focus_sounds": focus_sounds,
        "story_text": [p["text"] for p in story_json["pages"]],
        "images": {
            "cover": image_paths[0] if len(image_paths) > 0 else "",
            "story": image_paths[1:] if len(image_paths) > 1 else [""] * 8
        },
        "questions": story_json["comprehension_questions"],
        "writing_worksheet": story_json["writing_worksheet"],
        "decodable_words": story_json["decodable_words_used"],
        "tricky_words": story_json["tricky_words_used"]
    }
    
    # Write the mapped dict to disk for debugging if needed
    with open(work_dir / "content_map.json", "w") as f:
        json.dump(book_content_map, f, indent=2)
        
    final_pdf_path = str(work_dir / f"{parent_input['child_name']}_Level{level}.pdf")
    
    try:
        assemble_book(
            content=book_content_map,
            templates_dir="../templates/html",
            output_path=final_pdf_path,
            impose=True  # Ensure A5 booklet format
        )
        print(f"-> Successfully created PDF at: {final_pdf_path}")
    except Exception as e:
        print(f"Error assembling PDF. Ensure WeasyPrint is installed.\n{e}")
        
    total_time = time.time() - start_time
    print(f"\n--- PIPELINE COMPLETE IN {total_time:.2f} SECONDS ---")


if __name__ == "__main__":
    test_input = {
        "child_name": "Rizwan",
        "friend_name": "Hamza",
        "location": "the large park in Doha",
        "interest": "dinosaurs",
        "level": 2,
        "template_id": "lost_thing"
    }
    
    out_dir = "../output/pipeline_tests"
    run_pipeline(test_input, out_dir)
