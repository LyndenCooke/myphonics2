"""
Generate a complete sample book with real AI-generated images.
Uses Gemini API for illustrations.
"""

import os
import json
import base64
import requests
from pathlib import Path

# Configuration
GEMINI_API_KEY = "AIzaSyCB5IGksssm0OKzA69E7vWf1gWu8Y8A5k8"
OUTPUT_DIR = Path(__file__).parent / "sample_book"
IMAGES_DIR = OUTPUT_DIR / "images"

# Sample book content - Level 3, Lost Thing template
BOOK_CONTENT = {
    "title": "Sam and the Lost Dinosaur",
    "child_name": "Sam",
    "friend_name": "Ali",
    "level": 3,
    "level_name": "Longer Sounds",
    "level_colour": "#22C55E",
    "focus_sounds": ["ai", "ee", "igh", "oa", "oo"],
    "all_sounds": ["s", "a", "t", "p", "i", "n", "m", "d", "g", "o", "c", "k", "ck", "e", "u", "r", "h", "b", "f", "l", "j", "v", "w", "x", "y", "z", "ch", "sh", "th", "ng", "ai", "ee", "igh", "oa", "oo"],
    "story": [
        "Sam was at the park. It was a bright, sunny day. Sam felt happy.",
        "Sam saw something on the ground. It was a toy dinosaur! Sam picked it up.",
        "Sam looked at the dinosaur. \"This is not mine,\" said Sam. \"I need to find who it belongs to.\"",
        "Sam saw Ali by the tree. \"Is this yours?\" asked Sam. \"No,\" said Ali. \"But I will help you look!\"",
        "Sam and Ali went to the pond. They asked a boy on the bench. \"Not mine,\" he said.",
        "Then Sam heard a sound. Someone was looking for something. \"My dinosaur!\" said a voice.",
        "It was a girl with big brown eyes. \"You found it! Thank you so much!\" she said with a big smile.",
        "Sam and Ali walked back. Sam felt good inside. It feels nice to help."
    ],
    "decodable_words": ["park", "bright", "sunny", "happy", "ground", "dinosaur", "picked", "looked", "need", "find", "tree", "help", "pond", "bench", "sound", "looking", "brown", "smile", "walked", "feels", "nice"],
    "tricky_words": ["was", "the", "said", "to", "I", "you", "they", "someone", "thank"],
    "questions": {
        "retrieval": "What did Sam find on the ground at the park?",
        "inference": "How do you think the girl felt when Sam gave back her dinosaur?",
        "vocabulary": "What does the word 'bright' mean in the story?",
        "prediction": "What do you think Sam would do if he found something lost again?"
    },
    "worksheet": {
        "instruction": "Write these words from the story:",
        "items": ["park", "dinosaur", "sunny", "happy"]
    }
}

# Character description for consistent images
CHARACTER_DESC = """A friendly 6-year-old child named Sam:
- Medium skin tone
- Short dark brown hair
- Wearing a bright green t-shirt and blue jeans
- Cheerful, kind expression
- Simple, clean children's book illustration style
- White or light background
- Warm, friendly colours"""

ILLUSTRATION_PROMPTS = [
    # Cover
    f"Children's book cover illustration: {CHARACTER_DESC}. Sam is holding a toy dinosaur and smiling warmly. The background should be simple and light. Style: warm, professional children's book illustration, suitable for print.",

    # Story pages 1-8
    f"Children's book illustration: {CHARACTER_DESC}. Sam is standing in a sunny park with green grass and trees. Sam looks happy and content. White/light background, simple composition, children's book style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam is bending down to look at a small toy dinosaur on the grass. Curious expression on Sam's face. Simple, clean children's book style with light background.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam is holding the toy dinosaur and looking thoughtful, as if thinking about what to do. Simple background, warm children's book illustration style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam is showing the toy dinosaur to another child (Ali, similar age, wearing a red shirt). They are standing near a tree. Friendly interaction, children's book style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam and Ali (friend in red shirt) are at a pond in the park, talking to a boy sitting on a bench. Simple park scene, children's book illustration style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam is turning around with a hopeful expression, as if hearing something. Ali stands nearby. Park setting, light background, children's book style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam is handing the toy dinosaur to a happy girl with brown hair in a yellow dress. The girl looks delighted. Warm, joyful scene, children's book style.",

    f"Children's book illustration: {CHARACTER_DESC}. Sam and Ali walking together in the park, both smiling. Sunset/warm light. Peaceful, satisfied feeling. Clean children's book illustration style."
]


def generate_image_gemini(prompt: str, filename: str) -> str:
    """Generate an image using Gemini Image API and save it."""

    # Use gemini-2.5-flash-image model (from ListModels)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={GEMINI_API_KEY}"

    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["image", "text"]
        }
    }

    print(f"Generating: {filename}...")

    try:
        response = requests.post(url, headers=headers, json=data, timeout=120)

        if response.status_code != 200:
            print(f"  API Error: {response.status_code} - {response.text[:300]}")
            return ""

        result = response.json()

        # Extract image from Gemini response
        if "candidates" in result and len(result["candidates"]) > 0:
            parts = result["candidates"][0].get("content", {}).get("parts", [])
            for part in parts:
                if "inlineData" in part:
                    image_data = part["inlineData"]["data"]
                    image_bytes = base64.b64decode(image_data)

                    filepath = IMAGES_DIR / filename
                    with open(filepath, "wb") as f:
                        f.write(image_bytes)

                    print(f"  Saved: {filepath}")
                    return str(filepath)

        print(f"  Warning: No image in response for {filename}")
        return ""

    except Exception as e:
        print(f"  Error generating {filename}: {e}")
        return ""


def generate_all_images():
    """Generate all 9 images for the book."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    image_paths = {
        "cover": "",
        "story": []
    }

    # Generate cover
    image_paths["cover"] = generate_image_gemini(ILLUSTRATION_PROMPTS[0], "cover.png")

    # Generate 8 story pages
    for i in range(8):
        path = generate_image_gemini(ILLUSTRATION_PROMPTS[i + 1], f"page_{i+1}.png")
        image_paths["story"].append(path)

    return image_paths


def create_html_book(image_paths: dict):
    """Create the complete HTML book."""

    # Use relative paths for images
    cover_img = "images/cover.png" if image_paths["cover"] else "https://via.placeholder.com/400x300?text=Cover"
    story_imgs = [f"images/page_{i+1}.png" if p else f"https://via.placeholder.com/400x300?text=Page+{i+1}"
                  for i, p in enumerate(image_paths["story"])]

    level_colour = BOOK_CONTENT["level_colour"]

    # Build grapheme cells
    grapheme_cells = ""
    for sound in BOOK_CONTENT["all_sounds"]:
        if sound in BOOK_CONTENT["focus_sounds"]:
            grapheme_cells += f'<div class="grapheme-cell focus">{sound}</div>\n'
        else:
            grapheme_cells += f'<div class="grapheme-cell">{sound}</div>\n'

    # Build word grids
    green_words = "\n".join([f'<span class="word-item">{w}</span>' for w in BOOK_CONTENT["decodable_words"]])
    red_words = "\n".join([f'<span class="word-item">{w}</span>' for w in BOOK_CONTENT["tricky_words"]])

    # Build story pages
    story_pages_html = ""
    for i, (text, img) in enumerate(zip(BOOK_CONTENT["story"], story_imgs)):
        story_pages_html += f'''
        <div class="page story-page">
            <img class="story-illustration" src="{img}" alt="Scene {i+1}">
            <p class="story-text">{text}</p>
            <div class="page-number">{i + 4}</div>
        </div>
        '''

    # Build practice items
    practice_items = ""
    for item in BOOK_CONTENT["worksheet"]["items"]:
        practice_items += f'''
        <div class="practice-line">
            <span class="practice-label">{item}</span>
            <span class="practice-dashes"></span>
        </div>
        '''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{BOOK_CONTENT["title"]} - MyPhonicsBooks</title>
    <link href="https://fonts.googleapis.com/css2?family=Bitter:wght@400;600;700&family=DM+Sans:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --level-colour: {level_colour};
            --font-body: 'Bitter', Georgia, serif;
            --font-heading: 'DM Sans', Arial, sans-serif;
            --font-mono: 'Courier New', monospace;
            --text-primary: #1A1A1A;
            --text-secondary: #4B5563;
            --bg-page: #FFFFFF;
            --bg-offwhite: #FAFAFA;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: var(--font-body);
            color: var(--text-primary);
            background: #e0e0e0;
            padding: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 20px;
        }}

        h1, h2, h3, h4 {{
            font-family: var(--font-heading);
        }}

        /* A5 Page - 148mm x 210mm */
        .page {{
            width: 148mm;
            height: 210mm;
            background: var(--bg-page);
            position: relative;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            padding: 12mm;
        }}

        /* ===== COVER PAGE ===== */
        .cover-page {{
            background-color: var(--level-colour);
            color: white;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 12mm 10mm;
            text-align: center;
        }}

        .level-badge {{
            background: rgba(0,0,0,0.15);
            padding: 4px 14px;
            border-radius: 4px;
            font-family: var(--font-heading);
            font-size: 12pt;
            font-weight: 700;
            margin-bottom: 4mm;
        }}

        .sounds-row {{
            font-family: var(--font-mono);
            font-weight: 600;
            font-size: 14pt;
            letter-spacing: 3px;
            margin-bottom: 6mm;
        }}

        .cover-illustration {{
            width: 100%;
            max-width: 100mm;
            height: 85mm;
            object-fit: contain;
            margin-bottom: 6mm;
            border-radius: 4px;
        }}

        .book-title {{
            font-size: 22pt;
            line-height: 1.2;
            margin-bottom: 4mm;
        }}

        .subtitle {{
            font-family: var(--font-heading);
            font-size: 12pt;
            opacity: 0.95;
        }}

        /* ===== GUIDE PAGE ===== */
        .guide-page h2 {{
            color: var(--level-colour);
            font-size: 18pt;
            text-align: center;
            margin-bottom: 8mm;
        }}

        .guide-section {{
            margin-bottom: 8mm;
        }}

        .guide-section h3 {{
            font-size: 12pt;
            color: var(--text-primary);
            margin-bottom: 3mm;
        }}

        .guide-section ul {{
            padding-left: 5mm;
            font-size: 11pt;
            line-height: 1.5;
            color: var(--text-secondary);
        }}

        .guide-section li {{
            margin-bottom: 2mm;
        }}

        /* ===== PHONICS CHART ===== */
        .phonics-page h2 {{
            color: var(--level-colour);
            font-size: 18pt;
            text-align: center;
            margin-bottom: 3mm;
        }}

        .phonics-page .subtitle {{
            text-align: center;
            font-family: var(--font-heading);
            color: var(--text-secondary);
            font-size: 11pt;
            margin-bottom: 8mm;
        }}

        .grapheme-grid {{
            display: grid;
            grid-template-columns: repeat(7, 1fr);
            gap: 2mm;
        }}

        .grapheme-cell {{
            background: #F3F4F6;
            color: var(--text-primary);
            font-family: var(--font-mono);
            font-size: 14pt;
            font-weight: bold;
            text-align: center;
            padding: 4mm 0;
            border: 1px solid #E5E7EB;
        }}

        .grapheme-cell.focus {{
            background: var(--level-colour);
            color: white;
            border-color: var(--level-colour);
        }}

        /* ===== STORY PAGES ===== */
        .story-page {{
            display: flex;
            flex-direction: column;
            padding: 8mm;
        }}

        .story-illustration {{
            width: 100%;
            height: 110mm;
            object-fit: contain;
            margin-bottom: 6mm;
            border-radius: 4px;
        }}

        .story-text {{
            font-size: 16pt;
            line-height: 1.5;
            color: var(--text-primary);
            flex: 1;
        }}

        .page-number {{
            position: absolute;
            bottom: 6mm;
            left: 0;
            right: 0;
            text-align: center;
            font-family: var(--font-heading);
            font-size: 10pt;
            color: #9CA3AF;
        }}

        /* ===== WORDS PAGES ===== */
        .words-page h2 {{
            color: var(--level-colour);
            font-size: 18pt;
            text-align: center;
            margin-bottom: 3mm;
        }}

        .words-page .subtitle {{
            text-align: center;
            font-family: var(--font-heading);
            color: var(--text-secondary);
            font-size: 11pt;
            margin-bottom: 10mm;
        }}

        .words-grid {{
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 4mm 8mm;
        }}

        .word-item {{
            font-size: 14pt;
            padding: 2mm 4mm;
            background: #DCFCE7;
            border-radius: 3px;
        }}

        .red-words-page .word-item {{
            background: #FEE2E2;
            color: #DC2626;
            font-weight: bold;
        }}

        /* ===== QUESTIONS PAGE ===== */
        .questions-page h2 {{
            color: var(--level-colour);
            font-size: 18pt;
            text-align: center;
            margin-bottom: 10mm;
        }}

        .question {{
            margin-bottom: 10mm;
            padding-left: 4mm;
            border-left: 2px solid var(--level-colour);
        }}

        .question-label {{
            display: block;
            font-family: var(--font-heading);
            font-size: 9pt;
            color: var(--level-colour);
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 2mm;
        }}

        .question p {{
            font-size: 12pt;
            line-height: 1.4;
        }}

        /* ===== WRITING PAGE ===== */
        .writing-page h2 {{
            color: var(--level-colour);
            font-size: 18pt;
            text-align: center;
            margin-bottom: 4mm;
        }}

        .writing-instruction {{
            text-align: center;
            font-family: var(--font-heading);
            color: var(--text-secondary);
            font-size: 11pt;
            margin-bottom: 10mm;
        }}

        .practice-line {{
            display: flex;
            align-items: flex-end;
            margin-bottom: 12mm;
        }}

        .practice-label {{
            font-size: 18pt;
            color: var(--level-colour);
            font-weight: bold;
            margin-right: 6mm;
            min-width: 25mm;
        }}

        .practice-dashes {{
            flex: 1;
            border-bottom: 2px dashed #D1D5DB;
            height: 16pt;
        }}

        /* ===== BACK COVER ===== */
        .back-cover {{
            background: var(--bg-offwhite);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
        }}

        .tricky-words-summary {{
            margin-bottom: 20mm;
            width: 80%;
        }}

        .tricky-words-summary h3 {{
            font-size: 12pt;
            color: var(--text-secondary);
            margin-bottom: 4mm;
        }}

        .tricky-words-summary p {{
            font-size: 12pt;
            line-height: 2;
            word-spacing: 3mm;
        }}

        .brand-section h1 {{
            font-size: 20pt;
            margin-bottom: 2mm;
            color: var(--level-colour);
        }}

        .brand-section p {{
            font-family: var(--font-heading);
            font-size: 11pt;
            color: var(--text-secondary);
        }}

        /* Print styles */
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .page {{
                box-shadow: none;
                margin: 0;
                page-break-after: always;
            }}
        }}
    </style>
</head>
<body>

    <!-- Page 1: Cover -->
    <div class="page cover-page">
        <div class="level-badge">Level {BOOK_CONTENT["level"]}</div>
        <div class="sounds-row">{" ".join(BOOK_CONTENT["focus_sounds"])}</div>
        <img class="cover-illustration" src="{cover_img}" alt="{BOOK_CONTENT["title"]}">
        <h1 class="book-title">{BOOK_CONTENT["title"]}</h1>
        <p class="subtitle">A story for <strong>{BOOK_CONTENT["child_name"]}</strong></p>
    </div>

    <!-- Page 2: Guide for Grown-Ups -->
    <div class="page guide-page">
        <h2>Guide for Grown-Ups</h2>

        <div class="guide-section">
            <h3>About This Book</h3>
            <ul>
                <li>This is a <strong>Level {BOOK_CONTENT["level"]}: {BOOK_CONTENT["level_name"]}</strong> book</li>
                <li>Your child is learning longer vowel sounds like <strong>ai, ee, igh, oa, oo</strong></li>
            </ul>
        </div>

        <div class="guide-section">
            <h3>Reading Tips</h3>
            <ul>
                <li>Point to each word as you read together</li>
                <li>Let your child sound out the <strong>green words</strong></li>
                <li>Help them with the <strong>red (tricky) words</strong></li>
                <li>Praise every attempt!</li>
            </ul>
        </div>

        <div class="guide-section">
            <h3>Word Types</h3>
            <ul>
                <li><strong>Green words:</strong> Words your child can sound out</li>
                <li><strong>Red words:</strong> Tricky words to learn by sight</li>
            </ul>
        </div>
    </div>

    <!-- Page 3: Phonics Chart -->
    <div class="page phonics-page">
        <h2>Sounds in This Book</h2>
        <p class="subtitle">The highlighted sounds are your focus sounds</p>
        <div class="grapheme-grid">
            {grapheme_cells}
        </div>
    </div>

    <!-- Pages 4-11: Story -->
    {story_pages_html}

    <!-- Page 12: Green Words -->
    <div class="page words-page">
        <h2>Green Words</h2>
        <p class="subtitle">Words you can sound out</p>
        <div class="words-grid">
            {green_words}
        </div>
    </div>

    <!-- Page 13: Red Words -->
    <div class="page words-page red-words-page">
        <h2>Red Words</h2>
        <p class="subtitle">Tricky words to learn</p>
        <div class="words-grid">
            {red_words}
        </div>
    </div>

    <!-- Page 14: Questions -->
    <div class="page questions-page">
        <h2>Questions to Talk About</h2>

        <div class="question">
            <span class="question-label">1. Find it in the story</span>
            <p>{BOOK_CONTENT["questions"]["retrieval"]}</p>
        </div>

        <div class="question">
            <span class="question-label">2. Think about it</span>
            <p>{BOOK_CONTENT["questions"]["inference"]}</p>
        </div>

        <div class="question">
            <span class="question-label">3. What does it mean?</span>
            <p>{BOOK_CONTENT["questions"]["vocabulary"]}</p>
        </div>

        <div class="question">
            <span class="question-label">4. What do you think?</span>
            <p>{BOOK_CONTENT["questions"]["prediction"]}</p>
        </div>
    </div>

    <!-- Page 15: Writing Practice -->
    <div class="page writing-page">
        <h2>Writing Practice</h2>
        <p class="writing-instruction">{BOOK_CONTENT["worksheet"]["instruction"]}</p>
        {practice_items}
    </div>

    <!-- Page 16: Back Cover -->
    <div class="page back-cover">
        <div class="tricky-words-summary">
            <h3>Tricky Words in This Book</h3>
            <p>{" &middot; ".join(BOOK_CONTENT["tricky_words"])}</p>
        </div>
        <div class="brand-section">
            <h1>MyPhonicsBooks</h1>
            <p>Personalised reading books for your child</p>
        </div>
    </div>

</body>
</html>'''

    # Save HTML
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    html_path = OUTPUT_DIR / "book.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\nBook saved to: {html_path}")
    return html_path


def main():
    print("=" * 50)
    print("MyPhonicsBooks - Sample Book Generator")
    print("=" * 50)
    print(f"\nGenerating: {BOOK_CONTENT['title']}")
    print(f"For: {BOOK_CONTENT['child_name']}")
    print(f"Level: {BOOK_CONTENT['level']} - {BOOK_CONTENT['level_name']}")
    print("\n")

    # Generate images
    print("Generating illustrations with Gemini API...")
    print("-" * 40)
    image_paths = generate_all_images()

    # Create HTML book
    print("\n" + "-" * 40)
    print("Creating HTML book...")
    html_path = create_html_book(image_paths)

    print("\n" + "=" * 50)
    print("DONE!")
    print(f"Open this file in your browser:")
    print(f"  {html_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()