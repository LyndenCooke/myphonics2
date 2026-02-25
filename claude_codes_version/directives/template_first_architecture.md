# Template-First Architecture

> **Core Principle:** The PDF template IS the product. We design a fixed HTML/CSS book template with placeholder slots. The AI only fills 25 variable slots. A deterministic script injects content and converts HTML to PDF.

---

## The Mental Model

Think **PandaDoc for children's books**:
- Fixed template
- Merge fields
- Data in
- Book out

The AI **never** decides layout, fonts, spacing, or positioning. The template handles all design. The AI writes story text, generates images, produces word lists, and writes questions. That is its entire job.

---

## Why Template-First?

1. **Consistency** — Every book looks professionally designed, every time
2. **Speed** — No layout decisions at generation time = faster output
3. **Testability** — Template can be tested once, works for all content
4. **Iteration** — Change design in one place, affects all books
5. **Print reliability** — Layout tested for A4 folding once, never again
6. **Cost control** — AI tokens only spent on content, not structure

---

## The 25 Variable Slots

These are the ONLY variables the AI/system provides. Everything else is fixed in the template.

### Book Metadata (5 slots)
| Slot | Description | Example |
|------|-------------|---------|
| `{{BOOK_TITLE}}` | Generated title for this story | "Sam and the Lost Dinosaur" |
| `{{CHILD_NAME}}` | Child's first name | "Sam" |
| `{{LEVEL_NUMBER}}` | Reading level 1-6 | "3" |
| `{{LEVEL_NAME}}` | Human-readable level name | "Longer Sounds" |
| `{{LEVEL_COLOUR}}` | Hex code for level | "#22C55E" |

### Story Content (10 slots)
| Slot | Description |
|------|-------------|
| `{{PAGE_1_TEXT}}` | Story page 1 text (2-6 sentences) |
| `{{PAGE_2_TEXT}}` | Story page 2 text |
| `{{PAGE_3_TEXT}}` | Story page 3 text |
| `{{PAGE_4_TEXT}}` | Story page 4 text |
| `{{PAGE_5_TEXT}}` | Story page 5 text |
| `{{PAGE_6_TEXT}}` | Story page 6 text |
| `{{PAGE_7_TEXT}}` | Story page 7 text |
| `{{PAGE_8_TEXT}}` | Story page 8 text |
| `{{COVER_IMAGE}}` | Path to cover illustration |
| `{{PAGE_X_IMAGE}}` | Path to story page illustration (8 total) |

### Educational Content (6 slots)
| Slot | Description |
|------|-------------|
| `{{PHONICS_CHART_HTML}}` | Pre-rendered HTML for sound chart |
| `{{GREEN_WORDS_LIST}}` | Comma-separated decodable words |
| `{{RED_WORDS_LIST}}` | Comma-separated tricky words |
| `{{QUESTION_1}}` | Retrieval question |
| `{{QUESTION_2}}` | Inference question |
| `{{QUESTION_3}}` | Vocabulary question |
| `{{QUESTION_4}}` | Prediction/opinion question |

### Worksheet Content (4 slots)
| Slot | Description |
|------|-------------|
| `{{WORKSHEET_INSTRUCTION}}` | Level-appropriate instruction |
| `{{WORKSHEET_CONTENT}}` | Trace letters, words, or sentences |
| `{{GROWN_UPS_GUIDE}}` | Parent guidance text |
| `{{TRICKY_WORDS_SUMMARY}}` | Back cover tricky words |

---

## Template File Structure

```
templates/
├── html/
│   ├── book_template.html      # Main 16-page book template
│   ├── pages/
│   │   ├── cover.html          # Page 1: Front cover
│   │   ├── grown_ups.html      # Page 2: Guide for Grown-Ups
│   │   ├── phonics_chart.html  # Page 3: Sound chart
│   │   ├── story_page.html     # Pages 4-11: Reusable story page
│   │   ├── green_words.html    # Page 12: Green words
│   │   ├── red_words.html      # Page 13: Red words
│   │   ├── questions.html      # Page 14: Questions
│   │   ├── worksheet.html      # Page 15: Writing practice
│   │   └── back_cover.html     # Page 16: Back cover
│   │
│   └── css/
│       ├── book.css            # Core book styles
│       ├── print.css           # Print-specific styles
│       ├── fonts.css           # Font declarations (infant 'a')
│       └── levels/
│           ├── level_1.css     # Rose Pink theme
│           ├── level_2.css     # Amber Orange theme
│           ├── level_3.css     # Leaf Green theme
│           ├── level_4.css     # Sky Blue theme
│           ├── level_5.css     # Royal Purple theme
│           └── level_6.css     # Teal theme
│
├── assets/
│   ├── fonts/
│   │   ├── SassoonInfant.woff2    # Primary story font (infant 'a')
│   │   └── SassoonPrimary.woff2   # Headers
│   │
│   └── icons/
│       ├── level_badge.svg        # Level indicator
│       └── logo.svg               # MyPhonicsBooks logo
│
└── sound_charts/
    ├── level_1_chart.html
    ├── level_2_chart.html
    ├── level_3_chart.html
    ├── level_4_chart.html
    ├── level_5_chart.html
    └── level_6_chart.html
```

---

## Assembly Script Pseudocode

```python
def assemble_book(content_json: dict, level: int) -> bytes:
    """
    Takes content JSON and produces a print-ready PDF.

    Args:
        content_json: Dictionary with all 25 variable values
        level: Reading level 1-6

    Returns:
        PDF bytes ready for download/email
    """

    # 1. Load the main template
    template = load_template("templates/html/book_template.html")

    # 2. Load level-specific CSS
    level_css = load_css(f"templates/html/css/levels/level_{level}.css")

    # 3. Load the pre-built phonics chart for this level
    phonics_chart = load_template(f"templates/sound_charts/level_{level}_chart.html")
    content_json["PHONICS_CHART_HTML"] = phonics_chart

    # 4. Replace all {{PLACEHOLDER}} slots with content
    for key, value in content_json.items():
        template = template.replace(f"{{{{{key}}}}}", value)

    # 5. Inject the level CSS
    template = template.replace("{{LEVEL_CSS}}", level_css)

    # 6. Convert HTML to PDF
    # Using WeasyPrint or Playwright
    pdf_bytes = html_to_pdf(template, page_size="A4", orientation="landscape")

    # 7. Apply booklet imposition for double-sided printing
    imposed_pdf = impose_booklet(pdf_bytes)

    return imposed_pdf
```

---

## Content JSON Structure

The AI and scripts produce this JSON. The assembly script consumes it.

```json
{
  "BOOK_TITLE": "Sam and the Lost Dinosaur",
  "CHILD_NAME": "Sam",
  "LEVEL_NUMBER": "3",
  "LEVEL_NAME": "Longer Sounds",
  "LEVEL_COLOUR": "#22C55E",

  "COVER_IMAGE": "/tmp/illustrations/cover.png",

  "PAGE_1_TEXT": "Sam was at the park. It was a sunny day. Sam was happy.",
  "PAGE_1_IMAGE": "/tmp/illustrations/page_1.png",
  "PAGE_2_TEXT": "Sam saw something on the ground. It was a toy dinosaur. Sam picked it up.",
  "PAGE_2_IMAGE": "/tmp/illustrations/page_2.png",

  "GREEN_WORDS_LIST": "park, sunny, ground, dinosaur, picked",
  "RED_WORDS_LIST": "was, the, said, there",

  "QUESTION_1": "What did Sam find at the park?",
  "QUESTION_2": "How do you think Sam felt when he found the dinosaur?",
  "QUESTION_3": "What does 'picked' mean in the story?",
  "QUESTION_4": "What would you do if you found a lost toy?",

  "WORKSHEET_INSTRUCTION": "Write these words from the story:",
  "WORKSHEET_CONTENT": "park  dinosaur  ground  happy",

  "GROWN_UPS_GUIDE": "This book focuses on vowel digraphs like 'ai', 'ee', and 'oa'. Encourage your child to sound out each word carefully.",
  "TRICKY_WORDS_SUMMARY": "the, was, said, there, some, come"
}
```

---

## The Division of Labour

### The Template (HTML/CSS) handles:
- Page dimensions (A4 landscape)
- Margins and bleed
- Font selection and sizing
- Image placement and sizing
- Text area dimensions
- Level colour theming
- Print imposition order
- Header/footer formatting
- Sound chart layout
- Question formatting
- Word list formatting
- Worksheet structure

### The AI handles:
- Story text (constrained to word bank)
- Illustration generation
- Comprehension questions
- Word list compilation
- Worksheet content

### The Scripts handle:
- Phonics validation (deterministic)
- Slot replacement (deterministic)
- HTML to PDF conversion (deterministic)
- Booklet imposition (deterministic)
- Image optimisation (deterministic)

---

## Level Colours (Updated)

| Level | Name | Hex Code | Use |
|-------|------|----------|-----|
| 1 | Rose Pink | `#E84B8A` | Cover, badges, headers |
| 2 | Amber Orange | `#F59E0B` | Cover, badges, headers |
| 3 | Leaf Green | `#22C55E` | Cover, badges, headers |
| 4 | Sky Blue | `#3B82F6` | Cover, badges, headers |
| 5 | Royal Purple | `#8B5CF6` | Cover, badges, headers |
| 6 | Teal | `#14B8A6` | Cover, badges, headers |

---

## Key Constraints

1. **No AI layout decisions** — Template is fixed. AI fills slots.
2. **No dynamic page counts** — Always 16 pages.
3. **No font variations** — Sassoon Infant for story text. Sassoon Primary for headers.
4. **No image size variations** — Images resized to exact template dimensions before injection.
5. **No content overflow** — Text must fit in designated areas. If too long, rewrite.
6. **White backgrounds on interior pages** — Clean, print-friendly.
7. **Level colour on cover only** — Interior pages are neutral.

---

## Testing the Template

Before generating any content:

1. Create a test JSON with sample content
2. Run the assembly script
3. Print the PDF on A4
4. Fold to A5 booklet
5. Verify:
   - Pages are in correct order
   - Text is readable
   - Images are correctly positioned
   - Margins allow for stapling
   - Level colour displays correctly
   - Font is the correct infant 'a' style

Only after the template passes physical print testing should content generation begin.