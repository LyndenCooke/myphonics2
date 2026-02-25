# MyPhonicsBooks — Template-First Architecture

> This directive replaces the previous approach. The PDF template IS the product. The AI fills slots. Nothing else.

## Core Principle

The book template is designed once by a human. It is a fixed PDF layout with clearly defined variable slots. The AI's only job is to generate content that gets injected into those slots. The AI never decides layout, font size, spacing, positioning, or page structure. Ever.

Think PandaDoc for children's books. You design the template. You define the merge fields. Data goes in. Book comes out. Same template every time.

---

## The Template

One template per level (6 templates total). Each template is identical in structure but differs in:
- Level colour (used for cover background, heading accents, highlighted graphemes)
- Phonics chart content (which graphemes appear and which are highlighted)
- Guide for Grown-Ups tips (adjusted per level)
- Writing practice format (tracing at Level 1, words at Level 3, sentences at Level 5)

### Template Format

**Recommended approach: HTML/CSS template → PDF conversion**

Why HTML/CSS over direct PDF:
- Easier to design and iterate (preview in browser instantly)
- CSS handles typography, spacing, and layout reliably
- Easy to mark variable slots with simple placeholder syntax
- WeasyPrint or Playwright converts to print-quality PDF
- Any web developer or designer can modify the template
- Responsive to content length (text reflows naturally)

The template is a set of HTML files with CSS styling:
```
templates/
├── cover.html            # Front cover layout
├── guide.html            # Guide for Grown-Ups (mostly static)
├── phonics_chart.html    # Sound chart with grid
├── story_page.html       # Single story page (reused 8 times)
├── green_words.html      # Decodable words page
├── red_words.html        # Tricky words page
├── questions.html        # Comprehension questions
├── writing_practice.html # Handwriting/grammar exercise
├── back_cover.html       # Back page with branding
├── book.html             # Master template that assembles all pages
├── styles.css            # All typography, layout, colours
└── print.css             # Print-specific overrides (margins, page breaks, imposition)
```

### Variable Slot Syntax

Use simple double-brace placeholders in the HTML templates:

```html
<!-- cover.html -->
<div class="cover" style="background-color: {{LEVEL_COLOUR}};">
  <div class="level-badge">Level {{LEVEL_NUMBER}}</div>
  <div class="sounds-row">{{LEVEL_SOUNDS}}</div>
  <img class="cover-illustration" src="{{COVER_IMAGE}}" alt="{{BOOK_TITLE}}">
  <h1 class="book-title">{{BOOK_TITLE}}</h1>
  <p class="subtitle">A story for <strong>{{CHILD_NAME}}</strong></p>
</div>
```

```html
<!-- story_page.html (reused 8 times) -->
<div class="story-page">
  <img class="story-illustration" src="{{PAGE_IMAGE}}" alt="Scene {{PAGE_NUMBER}}">
  <p class="story-text">{{PAGE_TEXT}}</p>
  <span class="page-number">{{PAGE_NUMBER}}</span>
</div>
```

```html
<!-- questions.html -->
<div class="questions-page">
  <h2>Questions to Talk About</h2>
  <div class="question">
    <span class="question-label">FINDING INFO:</span>
    <p>{{QUESTION_RETRIEVAL}}</p>
  </div>
  <div class="question">
    <span class="question-label">THINKING DEEPER:</span>
    <p>{{QUESTION_INFERENCE}}</p>
  </div>
  <div class="question">
    <span class="question-label">NEW WORDS:</span>
    <p>{{QUESTION_VOCABULARY}}</p>
  </div>
  <div class="question">
    <span class="question-label">YOUR IDEAS:</span>
    <p>{{QUESTION_PREDICTION}}</p>
  </div>
</div>
```

---

## Every Slot in the Template

### Fixed Content (never changes within a level)
| Page | Content | Source |
|------|---------|--------|
| Guide for Grown-Ups | Before/During/After reading tips | Static per level |
| Phonics Chart | Grapheme grid layout | Static per level |
| Writing Practice | Format and instructions | Static per level (trace/write/sentence) |
| Back Cover | Branding, tagline | Static globally |

### Variable Content (changes per book)
| Page | Slot | What the AI produces |
|------|------|---------------------|
| Cover | `{{BOOK_TITLE}}` | Generated from template name + personalisation |
| Cover | `{{CHILD_NAME}}` | From parent input |
| Cover | `{{COVER_IMAGE}}` | Generated illustration |
| Cover | `{{LEVEL_SOUNDS}}` | From level data (e.g., "s a t p i n") |
| Phonics Chart | `{{HIGHLIGHTED_SOUNDS}}` | Focus sounds for this specific book |
| Story × 8 | `{{PAGE_TEXT}}` | Decodable story text |
| Story × 8 | `{{PAGE_IMAGE}}` | Generated illustration |
| Green Words | `{{GREEN_WORDS_LIST}}` | Decodable words extracted from the story |
| Red Words | `{{RED_WORDS_LIST}}` | Tricky words used in the story |
| Questions | `{{QUESTION_RETRIEVAL}}` | Generated comprehension question |
| Questions | `{{QUESTION_INFERENCE}}` | Generated comprehension question |
| Questions | `{{QUESTION_VOCABULARY}}` | Generated comprehension question |
| Questions | `{{QUESTION_PREDICTION}}` | Generated comprehension question |
| Writing Practice | `{{PRACTICE_ITEMS}}` | Graphemes to trace, words to write, or sentence starters |

### Total variable slots per book: ~25
- 1 title
- 1 child name
- 9 images (cover + 8 story pages)
- 8 text blocks (story pages)
- 4 questions
- 1 green words list
- 1 red words list
- 1 writing practice content
- 1 highlighted sounds selection

That is the AI's entire job. Fill 25 slots.

---

## The Assembly Script

```python
# execution/assemble_book.py (pseudocode)

def assemble_book(template_level, content):
    """
    Takes a level template and generated content.
    Injects content into template slots.
    Converts to print-ready PDF.
    """
    
    # 1. Load the HTML templates for this level
    cover = load_template(f"templates/cover.html")
    guide = load_template(f"templates/guide_level_{template_level}.html")
    chart = load_template(f"templates/phonics_chart_level_{template_level}.html")
    story_page = load_template(f"templates/story_page.html")
    green_words = load_template(f"templates/green_words.html")
    red_words = load_template(f"templates/red_words.html")
    questions = load_template(f"templates/questions.html")
    writing = load_template(f"templates/writing_practice_level_{template_level}.html")
    back = load_template(f"templates/back_cover.html")
    
    # 2. Inject content into slots
    cover = cover.replace("{{BOOK_TITLE}}", content["title"])
    cover = cover.replace("{{CHILD_NAME}}", content["child_name"])
    cover = cover.replace("{{COVER_IMAGE}}", content["cover_image_path"])
    cover = cover.replace("{{LEVEL_SOUNDS}}", content["level_sounds"])
    cover = cover.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    
    # Highlight focus sounds in phonics chart
    chart = highlight_focus_sounds(chart, content["focus_sounds"])
    
    # Build 8 story pages
    story_pages = []
    for i in range(8):
        page = story_page.replace("{{PAGE_IMAGE}}", content["illustrations"][i])
        page = page.replace("{{PAGE_TEXT}}", content["story_text"][i])
        page = page.replace("{{PAGE_NUMBER}}", str(i + 4))
        story_pages.append(page)
    
    # Fill question slots
    questions = questions.replace("{{QUESTION_RETRIEVAL}}", content["questions"]["retrieval"])
    questions = questions.replace("{{QUESTION_INFERENCE}}", content["questions"]["inference"])
    questions = questions.replace("{{QUESTION_VOCABULARY}}", content["questions"]["vocabulary"])
    questions = questions.replace("{{QUESTION_PREDICTION}}", content["questions"]["prediction"])
    
    # Fill word lists
    green_words = green_words.replace("{{GREEN_WORDS_LIST}}", format_word_grid(content["decodable_words"]))
    red_words = red_words.replace("{{RED_WORDS_LIST}}", format_word_grid(content["tricky_words"]))
    
    # Fill writing practice
    writing = writing.replace("{{PRACTICE_ITEMS}}", format_practice(content["writing_items"]))
    
    # 3. Assemble full book HTML
    book_html = assemble_pages([
        cover, guide, chart,
        *story_pages,
        green_words, red_words,
        questions, writing, back
    ])
    
    # 4. Convert to PDF with booklet imposition
    pdf = html_to_pdf(book_html, impose_booklet=True)
    
    return pdf
```

This script is entirely deterministic. No AI. No decisions. It takes the template, fills the slots, outputs a PDF. If the template is well-designed, the output is well-designed. Every time.

---

## How the Template Gets Designed

**Phase 1 (MVP): You design it manually.**

Open your preferred design tool (Figma, Canva, or even Google Docs). Design one complete book page by page. Get it looking exactly how you want. This is the reference. Then convert that design into HTML/CSS templates with the placeholder slots.

Alternatively, use Canva to design the template, export each page type as an image/PDF, then use those as background layers in the HTML template with text overlaid on top. This means the "design" is literally a Canva export and the HTML just positions text and images on top of it.

**Phase 2: Refine with feedback.**

Generate 10 test books. Print them. Fold them. Show them to parents and teachers. Adjust the template based on feedback. The content generation pipeline does not change. Only the template changes.

**Phase 3: Scale.**

Once the template is locked, every book that comes out of the pipeline looks identical in quality. The AI fills slots. The template handles the design. That is the whole system.

---

## What This Means for Antigravity / Claude Code

**Antigravity's job:** Design the HTML/CSS templates. Make them look like RWI-quality printed books. Follow the print-book-design SKILL.md for specifications. Output: a set of HTML/CSS template files with {{PLACEHOLDER}} syntax for every variable slot.

**Claude Code's job:** Build the Python scripts that:
1. Call the APIs to generate content (story text, illustrations, questions, word lists)
2. Validate the phonics constraints
3. Inject content into the HTML template slots
4. Convert the assembled HTML to a print-ready PDF
5. Handle the booklet imposition for double-sided A4 printing

**Your job:** Design the template (or direct Antigravity to design it). Review it. Print it. Fold it. Decide if it looks like a real book. Iterate until it does.

---

## File Structure Update

```
myphonicsbooks/
├── templates/
│   ├── html/                          # THE PRODUCT — the fixed book templates
│   │   ├── cover.html
│   │   ├── guide_level_1.html
│   │   ├── guide_level_2.html
│   │   ├── ... (one per level)
│   │   ├── phonics_chart_level_1.html
│   │   ├── phonics_chart_level_2.html
│   │   ├── ... (one per level)
│   │   ├── story_page.html            # Reused 8 times per book
│   │   ├── green_words.html
│   │   ├── red_words.html
│   │   ├── questions.html
│   │   ├── writing_practice_level_1.html
│   │   ├── writing_practice_level_2.html
│   │   ├── ... (one per level)
│   │   ├── back_cover.html
│   │   ├── styles.css                 # Master stylesheet
│   │   └── print.css                  # Print-specific rules
│   │
│   └── assets/                        # Static design assets
│       ├── fonts/                     # Embedded fonts for PDF generation
│       ├── icons/                     # Level badges, decorative elements
│       └── branding/                  # MyPhonicsBooks logo, etc.
│
├── execution/
│   ├── assemble_book.py               # THE ASSEMBLY SCRIPT — fills slots, makes PDF
│   ├── generate_story_text.py         # Claude API — story content
│   ├── generate_illustrations.py      # Gemini API — all 9 images in one session
│   ├── validate_word_bank.py          # Deterministic phonics check
│   ├── research_location.py           # Perplexity API — location details
│   ├── check_image_consistency.py     # Gemini Vision — verify character consistency
│   ├── generate_preview.py            # Convert PDF pages to preview images
│   ├── pipeline_orchestrator.py       # Coordinates all steps
│   └── utils/
│       ├── api_clients.py
│       ├── word_bank.py
│       ├── tricky_words.py
│       ├── template_renderer.py       # Jinja2 or simple string replacement
│       └── pdf_converter.py           # HTML → PDF via WeasyPrint or Playwright
```

---

## Summary

The template is the product. Design it once. Make it beautiful. Make it print-ready. Then the AI fills 25 slots with personalised content. The assembly script injects content into the template and outputs a PDF. Same template, infinite books.

No AI makes design decisions. No AI chooses fonts. No AI decides layout. The template handles all of that. The AI writes a story, generates images, and produces word lists. That is its entire job.

Design the template first. Everything else follows.
