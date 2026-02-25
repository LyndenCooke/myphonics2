# MyPhonicsBooks — Personalised Print-at-Home Reading Books

> Mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md.

## What MyPhonicsBooks Does

Parents enter their child's name, interests, and reading level. The system generates a personalised, phonics-structured reading book as a print-ready PDF. The parent prints it at home on A4 paper, folds it in half, staples the spine, and their child has a real book — starring themselves, constrained to their exact phonics level.

**The problem:** Parents want to support their child's reading at home but don't know how. Generic books aren't matched to their child's phonics level. Personalised books are expensive hardbacks that take weeks to arrive and have no educational structure.

**The product:** A web app where parents generate custom reading books matched to their child's phonics ability, personalised with their name, interests, and world — delivered instantly as a printable PDF.

---

## Core Architecture: Template-First

> **The PDF template IS the product.**

Think **PandaDoc for children's books**:
- Fixed template
- Merge fields
- Data in
- Book out

We design a fixed HTML/CSS book template with placeholder slots (`{{BOOK_TITLE}}`, `{{PAGE_TEXT}}`, `{{PAGE_IMAGE}}`, etc.). The AI only fills **25 variable slots**. A deterministic script injects the content into the template and converts HTML to PDF via WeasyPrint or Playwright.

**The AI never decides layout, fonts, spacing, or positioning.** The template handles all design. The AI writes story text, generates images, produces word lists, and writes questions. That is its entire job.

### Why Template-First Works

1. **Consistency** — Every book looks professionally designed, every time
2. **Speed** — No layout decisions at generation time = faster output
3. **Testability** — Template tested once, works for all content
4. **Iteration** — Change design in one place, affects all books
5. **Print reliability** — Layout tested for A4 folding once, never again
6. **Cost control** — AI tokens only spent on content, not structure

---

## The 3-Layer Architecture (DOE Framework)

**Layer 1: Directive (What to do)** — SOPs in Markdown, stored in `directives/`. Define the goals, inputs, tools, outputs, and edge cases for each step.

**Layer 2: Orchestration (Decision making)** — You. Intelligent routing between generation steps. Read directives, call execution scripts, handle errors, validate output, update directives with learnings.

**Layer 3: Execution (Doing the work)** — Deterministic Python scripts in `execution/`. API calls, text generation, image generation, PDF assembly, quality checks. Reliable, testable, fast.

---

## The Fixed Book Structure (16 Pages)

Every book is **16 pages**. This never changes. The layout is A4 landscape, printed double-sided, folded in half to create an A5 booklet.

```
Page 1:   Front cover — title, child's name, illustration, level indicator
Page 2:   Guide for Grown-Ups — parent instructions
Page 3:   Phonics Chart — sounds for this level, highlighted focus sounds
Pages 4–11: Story — 8 pages, image top 60%, text bottom 40%
Page 12:  Green Words — decodable words from the story
Page 13:  Red Words — tricky words from the story
Page 14:  Questions to Talk About — 4 comprehension questions
Page 15:  Writing Practice — trace/write activities by level
Page 16:  Back cover — tricky words summary + branding
```

### Page Specifications

**Front Cover (Page 1)**
- Solid level colour background (NO gradients, NO patterns)
- Clean illustration, child character featured prominently
- Book title in white/cream text
- Level badge in corner
- "A MyPhonicsBooks Book" branding
- "Personalised for [child's name]"
- **NO rounded frames, NO app-style design**

**Guide for Grown-Ups (Page 2)**
- White background
- How to read this book
- Sounds being learned at this level
- Reading tips for parents
- Green words / Red words explanation

**Phonics Chart (Page 3)**
- White background
- "Sounds in This Book" header
- New sounds highlighted in level colour
- Previous sounds listed below
- Each grapheme with example word

**Story Pages (Pages 4–11)**
- White background
- Image: top 60% of page (NO rounded frames, NO dark backgrounds)
- Text: bottom 40% of page
- Page number in footer
- Font: Sassoon Infant (infant 'a' style — CRITICAL)
- Text: 2–4 sentences at Levels 1–2, 4–6 at Levels 3–4, 6–8 at Levels 5–6

**Green Words (Page 12)**
- Header: "Green Words" with green accent
- Subheader: "Words you can sound out"
- Words in light green boxes
- 3-4 columns

**Red Words (Page 13)**
- Header: "Red Words" with red accent
- Subheader: "Tricky words to learn"
- Words in light red boxes
- Same layout as Green Words

**Questions to Talk About (Page 14)**
- 4 numbered questions:
  1. Retrieval (answer in text)
  2. Inference (reading between lines)
  3. Vocabulary (word meaning)
  4. Prediction/Opinion (open-ended)

**Writing Practice (Page 15)**
- Level 1–2: Trace and copy graphemes and words
- Level 3–4: Write words from story, write a sentence
- Level 5–6: Write sentences about the story

**Back Cover (Page 16)**
- Solid level colour background
- Tricky words summary
- Level indicator
- MyPhonicsBooks logo and URL

---

## Level Colours

| Level | Name | Hex Code |
|-------|------|----------|
| 1 | Rose Pink | `#E84B8A` |
| 2 | Amber Orange | `#F59E0B` |
| 3 | Leaf Green | `#22C55E` |
| 4 | Sky Blue | `#3B82F6` |
| 5 | Royal Purple | `#8B5CF6` |
| 6 | Teal | `#14B8A6` |

---

## The 10 Story Templates

| # | Template Name | Core Arc | Key Emotional Beat |
|---|--------------|----------|-------------------|
| 1 | The Adventure | Child goes somewhere new | Courage and curiosity |
| 2 | The Lost Thing | Child finds and returns something | Responsibility and kindness |
| 3 | The New Friend | Child meets someone different | Acceptance and friendship |
| 4 | The Big Day | Birthday, first day, or special event | Excitement and anticipation |
| 5 | The Helper | Child solves a problem for someone | Empathy and resourcefulness |
| 6 | The Discovery | Child finds a secret or hidden place | Wonder and imagination |
| 7 | The Pet Story | Child and animal companion | Care and companionship |
| 8 | The Sport/Game | Child in a competition or team activity | Perseverance and teamwork |
| 9 | The Weather Day | Rain, snow, or sunshine changes the day | Adaptability and fun |
| 10 | The Family Day | Trip or outing (child-focused) | Belonging and togetherness |

---

## The 6 Reading Levels

### Level 1 — "First Sounds" (Phase 2)
- **Graphemes:** s, a, t, p, i, n, m, d, g, o, c, k, ck, e, u, r, h, b, f, ff, l, ll, ss
- **Word structure:** CVC only
- **Tricky words:** the, to, I, no, go, into
- **Sentences:** 3–5 words, 1–2 per page

### Level 2 — "New Sounds" (Early Phase 3)
- **New graphemes:** j, v, w, x, y, z, zz, qu, ch, sh, th, ng, nk
- **Word structure:** CVC + consonant digraphs
- **Tricky words:** + he, she, we, me, be, was, my, you, her, they, all, are
- **Sentences:** 4–6 words, 1–2 per page

### Level 3 — "Longer Sounds" (Late Phase 3)
- **New graphemes:** ai, ee, igh, oa, oo, ar, or, ur, ow, oi, ear, air, ure, er
- **Word structure:** CCVC, CVCC, vowel digraphs
- **Tricky words:** + said, so, have, like, some, come, were, there, little, one, do, when, out, what
- **Sentences:** 5–8 words, 2–3 per page

### Level 4 — "Blending" (Phase 4)
- **Focus:** Adjacent consonants (clusters), no new graphemes
- **Word structure:** CCVC, CVCC, CCVCC, CCCVC
- **Tricky words:** + oh, their, people, Mr, Mrs, looked, called, asked, could
- **Sentences:** 6–10 words, 3–4 per page

### Level 5 — "Split Sounds" (Phase 5)
- **New graphemes:** ay, ou, ie, ea, oy, ir, ue, aw, wh, ph, ew, oe, au, a-e, e-e, i-e, o-e, u-e
- **Word structure:** Multi-syllable words introduced
- **Tricky words:** + water, where, who, again, thought, through, work, mouse, many, laughed, because, different, any, eyes, friends, once, please
- **Sentences:** 8–12 words, 4–5 per page

### Level 6 — "Reading to Learn" (Phase 5c/6)
- **New graphemes:** Suffixes (-tion, -sion, -ous, -ly, -ment, -ness, -ful, -less), prefixes (un-, re-, pre-, dis-)
- **Word structure:** Complex multi-syllable words
- **Tricky words:** + eight, beautiful, children, important, interesting, animals, everybody, special, favourite
- **Sentences:** 10–15 words, 5–6 per page

---

## The Non-Negotiable Constraint

**Every word in the story text must be either:**

1. **Decodable** at the selected level — the child can sound it out using only the graphemes they have been taught, OR
2. **A listed tricky word** for that level or any previous level.

**There are no exceptions.** The quality gate validates this using a **deterministic Python script** (not LLM). Any violation triggers a rewrite.

---

## Content Guardrails

### Stories Focus on Child + Friend ONLY
- **DO:** Feature the named child as protagonist with a friend
- **DO NOT:** Include parents, guardians, or home adults as characters
- No references to family structure
- If an adult must appear (shopkeeper, teacher): unnamed, brief, not central

### Islamic Values Alignment
Stories naturally reflect: kindness, honesty, responsibility, gratitude, respect

Stories must NOT include:
- Violence or weapons
- Illness, death, or loss
- Supernatural elements (ghosts, witches, magic)
- Content contradicting Islamic principles
- Stereotypical depictions

### British English Throughout
- Colour not color
- Organised not organized
- Mum not mom (but mum doesn't appear as character)

---

## The 7-Step Automated Pipeline

**Target: Under 90 seconds from form to preview. Cost: ~£0.15 per book.**

```
Step 1: Location Research (Perplexity) — ~5s, £0.01
Step 2: Story Generation (Claude) — ~15s, £0.03
Step 3: Phonics Validation (Python) — ~1s, £0.00
Step 4: Illustration Generation (Gemini) — ~45s, £0.08
Step 5: Consistency Check (Gemini Vision) — ~10s, £0.02
Step 6: PDF Assembly (Python) — ~5s, £0.00
Step 7: Preview Generation — ~3s, £0.00
```

### Critical: Image Generation
- Use Gemini API
- **Single conversation** for all 9 images (character consistency)
- Send character description first, then 9 illustration briefs sequentially

### Free Tier (Lead Magnet)
- 60 pre-generated generic books (10 templates × 6 levels)
- Static PDFs, no pipeline
- "[Child's Name]" placeholder — parents write in the name

---

## Directory Structure

```
myphonicsbooks/
├── CLAUDE.md
├── AGENTS.md
├── GEMINI.md
├── requirements.txt
│
├── directives/
│   ├── template_first_architecture.md
│   ├── personalisation_layer.md
│   ├── automated_pipeline.md
│   └── ...
│
├── skills/
│   └── print-book-design/
│       └── SKILL.md
│
├── execution/
│   ├── assemble_book.py
│   ├── validate_word_bank.py
│   ├── generate_story_text.py
│   ├── generate_illustrations.py
│   ├── pipeline_orchestrator.py
│   └── utils/
│       └── level_config.py
│
├── templates/
│   └── html/
│       ├── book_template.html
│       ├── pages/
│       │   ├── cover.html
│       │   ├── grown_ups.html
│       │   ├── phonics_chart.html
│       │   ├── story_page.html
│       │   ├── green_words.html
│       │   ├── red_words.html
│       │   ├── questions.html
│       │   ├── worksheet.html
│       │   └── back_cover.html
│       └── css/
│           ├── book.css
│           ├── print.css
│           └── levels/
│
├── data/
│   ├── graphemes_by_level.json
│   ├── tricky_words_by_level.json
│   ├── word_banks/
│   └── story_templates/
│       └── lost_thing.json
│
├── frontend/
│   └── src/
│
└── tests/
```

---

## Operating Principles

1. **The template is the product.** The AI fills slots. Design decisions live in the template, not in the AI.
2. **The word bank is the law.** No word passes unless decodable or a tricky word.
3. **Templates are moulds, not suggestions.** Structure is fixed. AI personalises content.
4. **HTML/CSS → PDF.** Not direct PDF generation. Easier to design, iterate, maintain.
5. **Gemini API for illustrations.** Single conversation for character consistency.
6. **Deterministic phonics validation.** Python script, not LLM. Faster and reliable.
7. **British English throughout.**
8. **Print-test everything.** A book that looks good on screen but folds wrong is failed.

---

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Template approach | HTML/CSS → PDF | Easier iteration, web-native design tools |
| PDF conversion | WeasyPrint or Playwright | Reliable, supports CSS |
| Image generation | Gemini API | Single conversation for consistency |
| Location research | Perplexity | Makes locations authentic |
| Phonics validation | Python (deterministic) | Faster, more reliable than LLM |
| Free tier | Pre-generated static PDFs | Zero cost per user |
| Paid tier | Full pipeline | ~90s, ~£0.15 per book |
| Book structure | 16 pages | Comprehensive learning resource |

---

## Build Order

**Step 1: Design the HTML/CSS book template**
- Follow `skills/print-book-design/SKILL.md` exactly
- Every page has `{{PLACEHOLDER}}` syntax
- Test print → fold → verify

**Step 2: Build the assembly script**
- `execution/assemble_book.py`
- Replace placeholders, convert to PDF, handle imposition

**Step 3: Build the phonics validation script**
- `execution/validate_word_bank.py`
- The quality gate — every word checked

**Step 4: Build the story generation script**
- `execution/generate_story_text.py`
- Claude API with word bank constraints

**Step 5: Build the illustration generation script**
- `execution/generate_illustrations.py`
- Gemini API, single conversation, 9 images

**Step 6: Build the pipeline orchestrator**
- `execution/pipeline_orchestrator.py`
- Coordinates all steps

---

## Summary

MyPhonicsBooks generates personalised, phonics-structured reading books. The PDF template is designed once. The AI fills 25 variable slots. A script injects content and outputs a PDF.

10 story templates × 6 reading levels = 60 book moulds. Target: 90 seconds, £0.15 per book.

**The template is the product. The AI fills slots. Design decisions live in the template, not in the AI.**