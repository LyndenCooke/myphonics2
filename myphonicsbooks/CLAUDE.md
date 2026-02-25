# MyPhonicsBooks — Personalised Print-at-Home Reading Books

> Mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md.

## What MyPhonicsBooks Does

Parents enter their child's name, interests, and reading level. The system generates a personalised, phonics-structured reading book as a print-ready PDF. The parent prints it at home on A4 paper, folds it in half, staples the spine, and their child has a real book — starring themselves, constrained to their exact phonics level.

**The problem:** Parents want to support their child's reading at home but don't know how. Generic books aren't matched to their child's phonics level. Personalised books are expensive hardbacks that take weeks to arrive and have no educational structure.

**The product:** A web app where parents generate custom reading books matched to their child's phonics ability, personalised with their name, interests, and world — delivered instantly as a printable PDF.

---

## Core Architecture: Template-Based Generation

MyPhonicsBooks does NOT generate books from scratch each time. It uses 10 fixed story templates across 6 reading levels (60 book moulds total). The AI's job is constrained: personalise the variables, generate decodable text within strict phonics rules, and produce illustrations. Everything else — layout, page count, structure, question format — is fixed.

```
                    ┌─────────────────────────────────┐
                    │       PERSONALISATION INPUT       │
                    │                                    │
                    │  Child's name                      │
                    │  Friend/sibling names               │
                    │  Location (city/town)               │
                    │  Interests (dinosaurs, space, etc.) │
                    │  Reading level (1–6)                │
                    └──────────┬────────────────────────┘
                               │
                               ▼
                    ┌─────────────────────────────────┐
                    │      STORY SELECTION ENGINE       │
                    │                                    │
                    │  Level → phonics phase + word bank  │
                    │  Interest → best-fit story type     │
                    │  (or parent picks from 10 options)  │
                    └──────────┬────────────────────────┘
                               │
                               ▼
        ┌──────────────────────────────────────────────┐
        │            CONTENT GENERATION                 │
        │                                                │
        │  Claude: story text (constrained to word bank) │
        │  Claude: comprehension questions               │
        │  Claude: writing worksheet content             │
        │  Midjourney/DALL-E: illustrations (style-ref)  │
        └──────────┬───────────────────────────────────┘
                   │
                   ▼
        ┌──────────────────────────────────────────────┐
        │           QUALITY GATE                        │
        │                                                │
        │  Claude: verify every word is decodable at     │
        │  the selected level OR is a listed tricky word │
        │  Flag and replace any violations               │
        └──────────┬───────────────────────────────────┘
                   │
                   ▼
        ┌──────────────────────────────────────────────┐
        │           PDF ASSEMBLY                        │
        │                                                │
        │  Pre-designed template (fixed layout)          │
        │  Inject: text, images, name, sounds chart      │
        │  Output: print-ready A4 landscape PDF          │
        │  (folds to A5 booklet)                         │
        └──────────────────────────────────────────────┘
```

**Why this works:**
- Fixed templates mean consistent, tested quality every time
- AI is constrained to personalisation only — not structural decisions
- Phonics word bank enforcement is non-negotiable and validated
- Same story works across 6 levels — parents see progression
- Print-at-home = instant delivery, zero fulfilment cost

---

## The 3-Layer Architecture (DOE Framework)

**Layer 1: Directive (What to do)** — SOPs in Markdown, stored in `directives/`. Define the goals, inputs, tools, outputs, and edge cases for each step.

**Layer 2: Orchestration (Decision making)** — You. Intelligent routing between generation steps. Read directives, call execution scripts, handle errors, validate output, update directives with learnings.

**Layer 3: Execution (Doing the work)** — Deterministic Python scripts in `execution/`. API calls, text generation, image generation, PDF assembly, quality checks. Reliable, testable, fast.

---

## The Fixed Book Structure

Every book is 12 pages. This never changes. The layout is A4 landscape, printed double-sided, folded in half to create an A5 booklet. Pages are ordered for booklet printing (imposition handled by the PDF assembly script).

```
Page 1:   Front cover — title, child's name, illustration, level indicator
Page 2:   Sound chart — graphemes and example words for this level
Pages 3–10: Story — 8 pages, one scene per page, illustration + text
Page 11:  Comprehension questions — 3–4 questions in fixed format
Page 12:  Back page — writing worksheet (top half) + word lists (bottom half)
```

### Page Specifications

**Front Cover (Page 1)**
- Full-colour illustration featuring the child's name character
- Book title (generated from story template + personalisation)
- Level indicator badge (colour-coded)
- Series branding: "A MyPhonicsBooks Book"
- Small print: "Personalised for [child's name]"

**Sound Chart (Page 2)**
- Header: "Sounds in this book"
- Grid of graphemes taught at this level, each with an example word and small illustration
- Separated into two sections: "Sounds you know" (this level + all previous) and "New sounds" (this level only)
- Clean, simple layout — black and white with accent colour for headers

**Story Pages (Pages 3–10)**
- Each page: one illustration (top 60% of page) + text (bottom 40%)
- Text: 2–4 sentences per page at Levels 1–2, 4–6 sentences at Levels 3–4, 6–8 sentences at Levels 5–6
- Every word must be decodable at the selected level OR appear on the tricky words list
- Illustration style: consistent across all 8 pages (same characters, same art style)
- Page number in footer

**Comprehension Questions (Page 11)**
- Header: "Talk about the story"
- 3–4 questions, always following this pattern:
  1. Retrieval: "What did [name] find in the [location]?" (answer is explicitly stated in text)
  2. Inference: "How do you think [name] felt when...?" (requires reading between the lines)
  3. Vocabulary: "What does the word [X] mean?" (targets a key word from the story)
  4. Prediction/Opinion: "What do you think will happen next?" or "What would you do?" (open-ended)
- Simple numbered layout, plenty of space for a child to point/discuss

**Back Page (Page 12)**
- Top half: Writing worksheet
  - At Levels 1–2: Letter formation practice (trace and copy the new graphemes)
  - At Levels 3–4: Word writing (write 4–6 words from the story using the target sounds)
  - At Levels 5–6: Sentence writing (write 2–3 sentences about the story using target vocabulary)
- Bottom half: Word lists
  - "Decodable words in this book" (words the child can sound out)
  - "Tricky words in this book" (words that must be memorised)
  - Both lists printed in a clear, large font

---

## The 10 Story Templates

Each template defines a narrative arc, a fixed set of 8 scenes, and illustration briefs for each scene. The personalisation variables (name, location, interests, friend names) slot into predefined positions within each scene.

| # | Template Name    | Core Arc                                  | Key Emotional Beat            |
|---|-----------------|-------------------------------------------|-------------------------------|
| 1 | The Adventure    | Child goes somewhere new                  | Courage and curiosity         |
| 2 | The Lost Thing   | Child finds and returns something         | Responsibility and kindness   |
| 3 | The New Friend   | Child meets someone different             | Acceptance and friendship     |
| 4 | The Big Day      | Birthday, first day, or special event     | Excitement and anticipation   |
| 5 | The Helper       | Child solves a problem for someone        | Empathy and resourcefulness   |
| 6 | The Discovery    | Child finds a secret or hidden place      | Wonder and imagination        |
| 7 | The Pet Story    | Child and animal companion                | Care and companionship        |
| 8 | The Sport/Game   | Child in a competition or team activity   | Perseverance and teamwork     |
| 9 | The Weather Day  | Rain, snow, or sunshine changes the day   | Adaptability and fun          |
| 10| The Family Day   | Trip or outing with family                | Belonging and togetherness    |

### Template Structure (example: "The Lost Thing")

Each template defines 8 scenes with placeholders:

```
Scene 1: [NAME] is at [LOCATION]. It is a [WEATHER] day.
Scene 2: [NAME] sees something on the ground. It is a [LOST_ITEM].
Scene 3: [NAME] picks it up. "This is not mine," says [NAME].
Scene 4: [NAME] asks [FRIEND]. "Is this yours?" "No," says [FRIEND].
Scene 5: [NAME] looks for the owner. [NAME] goes to the [PLACE_1].
Scene 6: [NAME] goes to the [PLACE_2]. Then [NAME] hears a sound.
Scene 7: It is [OWNER]. "[LOST_ITEM]!" says [OWNER]. "Thank you, [NAME]!"
Scene 8: [NAME] feels happy. It is good to help.
```

The AI generates the actual text by expanding these scene outlines into full decodable sentences at the target phonics level. The scene structure, emotional arc, and page breaks are fixed.

### Illustration Briefs

Each scene has a fixed illustration brief with variable slots:

```
Scene 1 illustration: "[NAME], a [DESCRIPTION] child, standing in [LOCATION] on a [WEATHER] day.
  Style: warm, friendly, semi-realistic children's book illustration.
  Consistent character throughout all 8 pages."
```

All 8 illustrations use the same style reference to maintain character and visual consistency.

---

## The 6 Reading Levels

Levels map to the Letters and Sounds phonics phases but use our own branding. Each level defines a permitted word bank and tricky word list. **The word bank is the law.** No word may appear in the story text unless it is decodable at that level or listed as a tricky word.

### Level 1 — "First Sounds" (Maps to Phase 2)

**Graphemes:** s, a, t, p, i, n, m, d, g, o, c, k, ck, e, u, r, h, b, f, ff, l, ll, ss

**Word structure:** CVC only (consonant-vowel-consonant). Examples: sat, pin, dog, cup, bed, huff, miss

**Tricky words:** the, to, I, no, go, into

**Sentence complexity:** 3–5 words per sentence. One sentence per line. Maximum 2 sentences per page.

**Example text:** "Sam sat on a mat. The dog sat on Sam."

---

### Level 2 — "New Sounds" (Maps to early Phase 3)

**New graphemes:** j, v, w, x, y, z, zz, qu, ch, sh, th, ng, nk

**Word structure:** CVC + consonant digraphs. Examples: chip, shop, thin, ring, jazz, quit

**Tricky words:** (all Level 1 tricky words) + he, she, we, me, be, was, my, you, her, they, all, are

**Sentence complexity:** 4–6 words per sentence. 1–2 sentences per page.

**Example text:** "Sam and Jess went to the shop. They got a big red box."

---

### Level 3 — "Longer Sounds" (Maps to late Phase 3)

**New graphemes:** ai, ee, igh, oa, oo (long), oo (short), ar, or, ur, ow, oi, ear, air, ure, er

**Word structure:** CCVC, CVCC, and words with vowel digraphs. Examples: train, sleep, night, boat, moon, park, sort, burn

**Tricky words:** (all previous) + said, so, have, like, some, come, were, there, little, one, do, when, out, what

**Sentence complexity:** 5–8 words per sentence. 2–3 sentences per page.

**Example text:** "It was a dark night. Sam looked up at the bright moon. 'I can see a star,' said Sam."

---

### Level 4 — "Blending" (Maps to Phase 4)

**New graphemes:** None new — this level focuses on adjacent consonants (consonant clusters)

**Word structure:** CCVC, CVCC, CCVCC, CCCVC. Examples: stop, clap, best, drink, sprint, strap

**Tricky words:** (all previous) + oh, their, people, Mr, Mrs, looked, called, asked, could

**Sentence complexity:** 6–10 words per sentence. 3–4 sentences per page.

**Example text:** "Sam and his best friend went to the pond. They clapped when a frog jumped out. 'Stop!' called Sam. The frog went splash into the long grass."

---

### Level 5 — "Split Sounds" (Maps to Phase 5a/5b)

**New graphemes:** ay, ou, ie, ea, oy, ir, ue, aw, wh, ph, ew, oe, au, a-e, e-e, i-e, o-e, u-e

**Alternative pronunciations:** e.g., "ea" in bread vs. bead, "ow" in cow vs. snow

**Word structure:** Multi-syllable words introduced. Examples: sunshine, outside, birthday, football

**Tricky words:** (all previous) + water, where, who, again, thought, through, work, mouse, many, laughed, because, different, any, eyes, friends, once, please

**Sentence complexity:** 8–12 words per sentence. 4–5 sentences per page.

**Example text:** "It was Sam's birthday and the sunshine made everything feel bright. Outside, his friends were waiting by the old stone bridge. 'Who wants to play first?' asked Sam, laughing as he threw a ball through the air."

---

### Level 6 — "Reading to Learn" (Maps to Phase 5c / Phase 6)

**New graphemes:** Suffixes (-tion, -sion, -ous, -ly, -ment, -ness, -ful, -less, -ed, -ing, -er, -est), prefixes (un-, re-, pre-, dis-)

**Word structure:** Complex multi-syllable words. Examples: adventure, carefully, excitement, wonderful, disappear, unhelpful

**Tricky words:** (all previous) + eight, beautiful, children, important, interesting, animals, everybody, special, favourite

**Sentence complexity:** 10–15 words per sentence. 5–6 sentences per page. Dialogue and description mixed.

**Example text:** "The discovery was quite unexpected. Sam had been carefully exploring the woodland behind the school when something interesting caught his eye. Underneath the oldest oak tree, partly hidden by beautiful wildflowers, was a small wooden door. 'That's impossible,' Sam whispered excitedly, kneeling down for a closer look."

---

## The Non-Negotiable Constraint

**Every word in the story text must be either:**

1. **Decodable** at the selected level — the child can sound it out using only the graphemes they have been taught at that level and all previous levels, OR
2. **A listed tricky word** for that level or any previous level — these are words the child is expected to recognise by sight.

**There are no exceptions.** If a word cannot be decoded and is not a tricky word, it must not appear. The quality gate agent validates this before the PDF is assembled. Any violation triggers a rewrite of the offending sentence.

This is the entire educational value proposition. Without this constraint, MyPhonicsBooks is just another personalised storybook. With it, the book is a genuine reading tool that a parent can trust.

---

## Tool Registry: APIs as Suppliers

### Text Generation
| Tool | Purpose | When to use |
|------|---------|-------------|
| Claude API | Story text, questions, worksheet content | All text generation — best at following strict constraints |
| Claude API | Quality gate (word-level validation) | Every book — verify decodability before PDF assembly |

### Image Generation
| Tool | Purpose | When to use |
|------|---------|-------------|
| Midjourney API | Story illustrations (8 per book) | Primary — best consistency with style references |
| DALL-E 3 | Fallback illustrations | If Midjourney unavailable or for rapid prototyping |
| Gemini Imagen | Alternative illustrations | Testing — evaluate quality vs Midjourney |

### PDF Assembly
| Tool | Purpose | When to use |
|------|---------|-------------|
| ReportLab | PDF generation from Python | Primary — full control over layout, fonts, positioning |
| WeasyPrint | HTML/CSS → PDF | Alternative — if HTML templates preferred |
| Pillow | Image processing, resizing, compositing | Every book — prepare illustrations for PDF insertion |

### Storage and Delivery
| Tool | Purpose | When to use |
|------|---------|-------------|
| Supabase | User accounts, order history, generated PDFs | Production |
| SQLite | Local development database | MVP development |
| Stripe | Payment processing | Production |
| AWS S3 / Supabase Storage | PDF file hosting and delivery | Production |

### Frontend
| Tool | Purpose | When to use |
|------|---------|-------------|
| React + Vite | Web app frontend | Gemini/Antigravity builds this |
| Tailwind CSS | Styling | Frontend |
| Framer Motion | Animations | Frontend |

---

## Multi-Step Pipeline

### Step 1: Parent Input (Frontend)

Parent fills in a form:
- Child's first name (required)
- Child's age (optional — used for interest suggestions)
- Friend or sibling name (optional — appears as secondary character)
- Location — city, town, or "the park" (defaults to a generic setting if blank)
- Interests — select from grid: dinosaurs, space, unicorns, football, animals, baking, nature, vehicles, music, art (multi-select, max 3)
- Reading level — parent-friendly selector:
  - "Just starting to sound out letters" → Level 1
  - "Knows letter sounds, reading simple words" → Level 2
  - "Reading short sentences with some longer sounds" → Level 3
  - "Reading sentences with blended sounds" → Level 4
  - "Reading longer sentences and simple stories" → Level 5
  - "Reading independently with expression" → Level 6
- Story choice — either "Surprise me" (system picks best fit for interests) or pick from 10 templates
- Purchase type — single book, level pack (10 books), full programme (60 books)

### Step 2: Story Selection (Orchestrator)

If parent chose "Surprise me":
- Map interests to best-fit story template (e.g., dinosaurs → The Discovery or The Adventure)
- For level packs: assign all 10 templates, personalise each
- For full programme: generate all 60 books (10 templates × 6 levels)

### Step 3: Text Generation (Claude)

For each book:
1. Load the story template scene outlines for the selected template and level
2. Load the word bank and tricky words for the selected level
3. Generate story text:
   - System prompt includes: word bank, tricky words, child's name, friend name, location, interests, scene outlines, sentence complexity rules
   - Claude generates 8 pages of story text constrained to the word bank
4. Generate comprehension questions (4 questions following the fixed pattern)
5. Generate writing worksheet content appropriate to the level
6. Generate decodable word list and tricky word list for this specific book

**Claude system prompt must include:**
```
You are a phonics reading book author. You write stories for children learning to read.

ABSOLUTE RULE: Every word you write must either:
1. Be decodable using ONLY these graphemes: [LEVEL_GRAPHEMES]
2. Be one of these tricky words: [LEVEL_TRICKY_WORDS]

There are NO exceptions. If you cannot write a sentence within these constraints, rewrite it until you can.

[SCENE_OUTLINES]
[PERSONALISATION_VARIABLES]
[SENTENCE_COMPLEXITY_RULES]
```

### Step 4: Quality Gate (Claude)

A separate Claude call validates the generated text:
1. Tokenise every word in the story text
2. Check each word against the level's word bank + tricky word list
3. Flag any word that is neither decodable nor a tricky word
4. If violations found: return the flagged words and the sentences they appear in
5. Orchestrator sends flagged sentences back to Step 3 for rewrite (max 3 retries)
6. If clean after validation: proceed to Step 5

**This step is non-negotiable and cannot be skipped.**

### Step 5: Image Generation

For each of the 8 story scenes:
1. Load the illustration brief from the story template
2. Inject personalisation variables (name, appearance, location)
3. Generate illustration using Midjourney/DALL-E with a consistent style reference
4. Process image: resize to fit page template, optimise for print (300 DPI)

For the front cover:
1. Generate a cover illustration featuring the main character and story theme
2. Overlay title text and level badge using Pillow

### Step 6: PDF Assembly (Deterministic)

No AI involved in this step. Purely deterministic Python script.

1. Load the fixed page template (layout, margins, text areas, image areas)
2. Inject all content into the template:
   - Page 1: Cover image + title + name + level badge
   - Page 2: Sound chart for the selected level (pre-designed, level-specific)
   - Pages 3–10: Story text + illustrations
   - Page 11: Comprehension questions
   - Page 12: Writing worksheet + word lists
3. Handle booklet imposition (page ordering for double-sided A4 printing that folds to A5)
4. Export as PDF (A4 landscape, 300 DPI images, embedded fonts)
5. Store PDF and return download URL

### Step 7: Delivery

- Single book: immediate download link + email with PDF attached
- Level pack: ZIP file with 10 PDFs + a "Reading Guide for Parents" PDF
- Full programme: ZIP with 60 PDFs organised into level folders + Reading Guide

---

## Directory Structure

```
myphonicsbooks/
├── CLAUDE.md                          # This file — system prompt
├── AGENTS.md                          # Mirror of CLAUDE.md
├── GEMINI.md                          # Mirror of CLAUDE.md
├── .env                               # API keys (never commit)
├── .env.example                       # Template for env vars
├── .gitignore
├── requirements.txt                   # Python dependencies
│
├── directives/                        # Layer 1: SOPs
│   ├── generate_story.md              # Story text generation rules
│   ├── validate_phonics.md            # Quality gate validation rules
│   ├── generate_illustrations.md      # Image generation workflow
│   ├── assemble_pdf.md                # PDF assembly specification
│   ├── onboard_parent.md              # Parent input flow
│   └── manage_orders.md               # Order processing and delivery
│
├── execution/                         # Layer 3: Deterministic scripts
│   ├── generate_story_text.py         # Claude API — story generation
│   ├── generate_questions.py          # Claude API — comprehension questions
│   ├── generate_worksheet.py          # Claude API — writing worksheet content
│   ├── validate_word_bank.py          # Quality gate — phonics validation
│   ├── generate_illustrations.py      # Midjourney/DALL-E — illustrations
│   ├── generate_cover.py             # Cover image composition
│   ├── assemble_pdf.py               # ReportLab — PDF assembly
│   ├── impose_booklet.py             # Page reordering for booklet printing
│   ├── process_order.py              # Order orchestration (single/pack/programme)
│   ├── user_db.py                     # Database operations (SQLite MVP / Supabase prod)
│   ├── deliver_book.py               # Email delivery + download link generation
│   │
│   └── utils/
│       ├── api_clients.py             # Centralised API client initialisation
│       ├── word_bank.py               # Phonics word banks per level (THE LAW)
│       ├── tricky_words.py            # Tricky word lists per level
│       ├── story_templates.py         # 10 story template definitions
│       ├── image_utils.py             # Image resizing, DPI conversion, compositing
│       ├── pdf_helpers.py             # PDF layout utilities, font loading
│       └── level_config.py            # Level definitions, graphemes, sentence rules
│
├── templates/                         # Fixed design assets
│   ├── pdf_layout/                    # Page templates (cover, story, questions, worksheet)
│   │   ├── cover_template.py          # Cover page layout definition
│   │   ├── sound_chart_template.py    # Sound chart layout per level
│   │   ├── story_page_template.py     # Story page layout (image + text zones)
│   │   ├── questions_template.py      # Comprehension page layout
│   │   └── worksheet_template.py      # Writing worksheet + word list layout
│   │
│   ├── sound_charts/                  # Pre-designed sound chart data per level
│   │   ├── level_1_sounds.json
│   │   ├── level_2_sounds.json
│   │   ├── level_3_sounds.json
│   │   ├── level_4_sounds.json
│   │   ├── level_5_sounds.json
│   │   └── level_6_sounds.json
│   │
│   └── style_references/             # Midjourney style reference images
│       └── myphonicsbooks_style.png     # The consistent illustration style
│
├── data/                              # Phonics data (the knowledge base)
│   ├── graphemes_by_level.json        # Which graphemes are taught at each level
│   ├── word_banks/                    # Permitted words per level
│   │   ├── level_1_words.json
│   │   ├── level_2_words.json
│   │   ├── level_3_words.json
│   │   ├── level_4_words.json
│   │   ├── level_5_words.json
│   │   └── level_6_words.json
│   ├── tricky_words_by_level.json     # Tricky words per level (cumulative)
│   └── letters_and_sounds_mapping.json # Our levels → Letters and Sounds phases
│
├── frontend/                          # React web app (built by Gemini/Antigravity)
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── BookForm.jsx           # Parent input form
│   │   │   ├── LevelSelector.jsx      # Reading level picker (parent-friendly)
│   │   │   ├── StoryPicker.jsx        # Story template selector
│   │   │   ├── BookPreview.jsx        # Preview before purchase
│   │   │   ├── DownloadPage.jsx       # Post-purchase download
│   │   │   └── PricingCards.jsx       # Purchase options
│   │   └── utils/
│   │       └── api.js                 # API calls to backend
│   └── ...                            # Vite config, Tailwind, etc.
│
├── .tmp/                              # Temporary files (never commit)
│   ├── stories/                       # Generated story text (pre-validation)
│   ├── validated/                     # Post-validation story text
│   ├── illustrations/                 # Generated images
│   └── pdfs/                          # Assembled PDFs (before delivery)
│
├── db/                                # SQLite database (MVP, never commit)
│
└── tests/
    ├── test_word_bank_validation.py   # Verify word bank enforcement
    ├── test_story_generation.py       # Verify story output quality
    ├── test_pdf_assembly.py           # Verify PDF layout and imposition
    └── fixtures/
        ├── sample_level_1_story.json  # Known-good story for testing
        └── sample_book.pdf            # Reference PDF for visual comparison
```

---

## Environment Variables

```bash
# AI — Text Generation
ANTHROPIC_API_KEY=                     # Claude — story generation, validation, questions

# AI — Image Generation
MIDJOURNEY_API_KEY=                    # Midjourney — primary illustration engine
OPENAI_API_KEY=                        # DALL-E 3 — fallback illustrations
GOOGLE_GEMINI_API_KEY=                 # Gemini Imagen — alternative illustrations

# Storage
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_KEY=

# Payments
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=

# Email Delivery
RESEND_API_KEY=                        # Resend — transactional email with PDF attachment

# Feature Flags
STORAGE_BACKEND=sqlite                 # sqlite | supabase
IMAGE_ENGINE=dalle                     # dalle | midjourney | gemini
MAX_VALIDATION_RETRIES=3
ENABLE_LEVEL_PACKS=true
ENABLE_FULL_PROGRAMME=false            # Enable when all 60 templates tested
```

---

## Build Order

**Phase 1: Foundation + Word Banks**
1. Define phonics data: `graphemes_by_level.json`, word bank JSONs, tricky words
2. Build `validate_word_bank.py` — the quality gate (MOST CRITICAL SCRIPT)
3. Build `level_config.py` — level definitions, sentence rules, grapheme sets
4. Write tests for word bank validation
5. Build `user_db.py` (SQLite for MVP)

**Phase 2: Story Generation**
6. Define all 10 story templates with scene outlines and illustration briefs
7. Build `generate_story_text.py` — Claude-powered, word-bank-constrained
8. Build `generate_questions.py` — comprehension questions
9. Build `generate_worksheet.py` — writing worksheet content
10. Test: generate "The Lost Thing" at Level 3, validate all words pass quality gate

**Phase 3: PDF Assembly**
11. Design page templates in ReportLab (cover, sound chart, story page, questions, worksheet)
12. Build `assemble_pdf.py` — the deterministic assembly script
13. Build `impose_booklet.py` — page reordering for A4-fold-to-A5
14. Test: generate a complete book PDF, print it, fold it, verify it works physically

**Phase 4: Images**
15. Build `generate_illustrations.py` — DALL-E/Midjourney with style reference
16. Build `generate_cover.py` — cover composition with title overlay
17. Build `image_utils.py` — resizing, DPI, compositing
18. Test: full book with illustrations, verify print quality

**Phase 5: Frontend + Payments**
19. React web app: parent form, level selector, story picker, preview, download
20. Stripe integration: single book, level pack, full programme
21. Email delivery with PDF attachment
22. Supabase migration from SQLite

**Phase 6: Scale**
23. Complete all 60 book templates (10 stories × 6 levels)
24. Level pack generation (batch 10 books)
25. Full programme generation (batch 60 books)
26. Parent reading guide PDF
27. Sound mat downloads (bonus resource)
28. Classroom pack option (teacher enters 30 names)

---

## Operating Principles

1. **The word bank is the law.** No word passes into a book unless it is decodable or a listed tricky word. No exceptions. Ever.
2. **Templates are moulds, not suggestions.** The story structure, page count, and layout are fixed. AI personalises the content, not the structure.
3. **Research before building.** Understand Letters and Sounds phases properly before defining word banks.
4. **Check for tools first.** Reuse what exists in `execution/`.
5. **Self-anneal.** Fix → update tool → test → update directive → stronger.
6. **British English throughout.** Colour not color. Organised not organized. Mum not mom.
7. **Update directives as you learn.** Living documents. Do not overwrite without asking.
8. **Print-test everything.** A book that looks good on screen but folds wrong on paper is a failed book.

---

## Differentiation from Read Write Inc.

MyPhonicsBooks is **not** Read Write Inc. and must never be presented as such. Key differences:

- Our own level naming system (Level 1–6, not RWI's colour bands)
- Our own terminology: "decodable words" and "tricky words" (not "green words" and "red words")
- Our own sound chart design (not the RWI speed sounds chart)
- Stories are personalised to the child (RWI books are generic)
- Print-at-home format (RWI sells physical books through schools)
- Based on the Letters and Sounds government framework, which is public domain
- We do not reference, replicate, or imply association with Ruth Miskin Training or Read Write Inc.

---

## Future Expansion

- Sound mats per level (printable A4 reference sheets) — free lead magnet
- Phonics games (printable card games matching each level) — upsell
- Handwriting practice books (separate product line, same personalisation engine)
- Classroom packs (teacher enters class list, gets 30 personalised copies of the same book)
- Physical printing partnership (parent pays extra, book arrives printed and bound)
- Spanish/French/Arabic phonics adaptations (same engine, different language data)
- Parent dashboard showing child's progression across levels

---

## Summary

MyPhonicsBooks generates personalised, phonics-structured reading books for children. 10 story templates × 6 reading levels = 60 book moulds. The parent enters their child's details. Claude generates decodable text within strict phonics constraints. Illustrations are generated with a consistent style. A deterministic script assembles the PDF. The parent prints at home, folds, staples, and their child has a real book.

The word bank is the law. The template is the mould. The AI fills in the personal details. Everything else is fixed, tested, and reliable.

Build the word banks first. Everything else follows from there.
