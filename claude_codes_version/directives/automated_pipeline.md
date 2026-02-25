# Automated Pipeline

> **Target:** Form submission to PDF preview in under 90 seconds. Cost: approximately £0.15 per personalised book.

---

## The 7-Step Pipeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           PARENT INPUT                                   │
│  Name, Level, Location, Interests, Friend, Appearance                   │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 1: Location Research (Perplexity)                                 │
│  ~5 seconds | ~£0.01                                                     │
│  Input: Location string                                                  │
│  Output: Setting details, local landmarks, character names              │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 2: Story Generation (Claude)                                       │
│  ~15 seconds | ~£0.03                                                    │
│  Input: Story template, word bank, personalisation data, location data  │
│  Output: 8 pages of story text + questions + word lists + worksheet     │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 3: Phonics Validation (Python - Deterministic)                    │
│  ~1 second | £0.00                                                       │
│  Input: Story text, level number                                         │
│  Output: PASS or list of violations                                      │
│  If FAIL: Return to Step 2 with violations (max 3 retries)              │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 4: Illustration Generation (Gemini)                               │
│  ~45 seconds | ~£0.08                                                    │
│  Input: Character description, 9 illustration briefs                     │
│  Output: 9 images (cover + 8 story pages)                               │
│  CRITICAL: Single conversation for character consistency                │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 5: Consistency Check (Gemini Vision)                              │
│  ~10 seconds | ~£0.02                                                    │
│  Input: All 9 images                                                     │
│  Output: PASS or regeneration request for inconsistent images           │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 6: PDF Assembly (Python - Deterministic)                          │
│  ~5 seconds | £0.00                                                      │
│  Input: Content JSON, images, template                                   │
│  Output: Print-ready PDF with booklet imposition                        │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 7: Preview Generation                                              │
│  ~3 seconds | £0.00                                                      │
│  Input: Full PDF                                                         │
│  Output: Low-res preview images for web display                         │
└─────────────────────────────┴───────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  PREVIEW READY   │
                    │  ~84 seconds     │
                    │  ~£0.14 total    │
                    └─────────────────┘
```

---

## Step 1: Location Research (Perplexity)

**Purpose:** Make Doha look like Doha and London look like London.

**API:** Perplexity Sonar

**Prompt template:**
```
I need setting details for a children's book set in {location}.

Provide:
1. Three specific local landmarks or places a child might visit (park, market, etc.)
2. Five common first names for children in this area
3. Two to three local environmental details (weather, plants, buildings)
4. Any specific vocabulary a child in this area would use

Keep responses brief and factual. Focus on what a 5-7 year old would recognise.
```

**Output structure:**
```json
{
  "landmarks": ["The Corniche", "Souq Waqif", "Aspire Park"],
  "names": ["Ahmed", "Fatima", "Yusuf", "Mariam", "Layla"],
  "environment": ["palm trees", "hot sunny days", "modern towers"],
  "vocabulary": ["souq", "corniche"]
}
```

**Fallback:** If location not recognised, use default UK Urban profile.

---

## Step 2: Story Generation (Claude)

**Purpose:** Generate all text content constrained to word bank.

**API:** Claude API (claude-3-5-sonnet)

**System prompt:**
```
You are a phonics reading book author. You write stories for children learning to read.

ABSOLUTE RULE: Every word you write must either:
1. Be decodable using ONLY these graphemes: {level_graphemes}
2. Be one of these tricky words: {tricky_words}

There are NO exceptions. If you cannot write a sentence within these constraints, rewrite it until you can.

The story must follow this structure exactly:
{scene_outlines}

Personalisation:
- Child's name: {child_name}
- Friend's name: {friend_name}
- Location: {location}
- Lost item: {lost_item}

Writing rules:
- {sentences_per_page} sentences per page
- {words_per_sentence} words per sentence
- British English only
- No parents or family members as characters
- Reflect values of kindness, honesty, responsibility
```

**Output structure:**
```json
{
  "pages": [
    {"page": 1, "text": "..."},
    {"page": 2, "text": "..."}
  ],
  "questions": {
    "retrieval": "...",
    "inference": "...",
    "vocabulary": "...",
    "prediction": "..."
  },
  "green_words": ["park", "sunny", "dinosaur"],
  "red_words": ["was", "the", "said"],
  "worksheet_words": ["park", "sunny", "ground"]
}
```

---

## Step 3: Phonics Validation (Python)

**Purpose:** Quality gate. Every word must be decodable or a tricky word.

**Implementation:** `execution/validate_word_bank.py`

**Algorithm:**
```python
def validate_story_text(text: str, level: int) -> ValidationResult:
    # Load word bank and tricky words for this level
    word_bank = load_word_bank(level)
    tricky_words = load_tricky_words(level)

    # Tokenise text
    words = tokenise(text)  # Handles punctuation, contractions

    # Check each word
    violations = []
    for word in words:
        word_lower = word.lower()
        if word_lower not in word_bank and word_lower not in tricky_words:
            if not is_decodable(word_lower, level):
                violations.append({
                    "word": word,
                    "context": get_sentence_context(text, word)
                })

    if violations:
        return ValidationResult(passed=False, violations=violations)
    return ValidationResult(passed=True)
```

**On failure:** Return violations to Claude for rewrite. Max 3 retries.

---

## Step 4: Illustration Generation (Gemini)

**Purpose:** Generate all 9 images with consistent character appearance.

**API:** Gemini API (gemini-2.0-flash-exp with image generation)

**CRITICAL:** All 9 images must be generated in a SINGLE conversation to maintain character consistency.

**Conversation flow:**

**Turn 1 (Character establishment):**
```
I'm creating illustrations for a children's reading book.

The main character is:
- Name: {child_name}
- Appearance: {appearance_description}

The art style should be:
- Warm, friendly, semi-realistic children's book illustration
- Clean lines, soft colours
- White or light backgrounds
- Suitable for print at 300 DPI

Please confirm you understand the character before I send the illustration briefs.
```

**Turn 2-10 (One image per turn):**
```
Generate illustration {n} of 9:

Scene: {illustration_brief}

Remember:
- Same character as established
- Consistent art style
- Print-ready quality
```

**Save each image immediately** after generation.

---

## Step 5: Consistency Check (Gemini Vision)

**Purpose:** Verify character consistency across all images.

**API:** Gemini Vision

**Prompt:**
```
I have 9 illustrations from a children's book. They should all show the same main character.

Please check:
1. Is the main character consistent across all images? (same appearance, clothing, features)
2. Is the art style consistent?
3. Are there any images that look noticeably different?

If any images are inconsistent, tell me which ones need to be regenerated.
```

**On failure:** Regenerate specific images (within same conversation context if possible).

---

## Step 6: PDF Assembly (Python)

**Purpose:** Deterministic assembly of all content into print-ready PDF.

**Implementation:** `execution/assemble_book.py`

**Process:**
1. Load HTML template
2. Load level-specific CSS
3. Replace all `{{PLACEHOLDER}}` slots with content
4. Embed images (resized to exact dimensions, 300 DPI)
5. Convert HTML to PDF (WeasyPrint or Playwright)
6. Apply booklet imposition

**Output:** PDF file, A4 landscape, optimised for double-sided printing.

---

## Step 7: Preview Generation

**Purpose:** Create web-friendly preview images.

**Process:**
1. Extract first 4 pages from PDF
2. Convert to PNG at screen resolution (150 DPI)
3. Generate thumbnail for book listing
4. Store preview images for web display

---

## Error Handling

### Validation Failure (Step 3)
- Retry up to 3 times
- Each retry includes specific violations
- If still failing after 3 retries: alert human operator

### Image Generation Failure (Step 4)
- Retry individual image up to 2 times
- If character inconsistent: restart entire illustration sequence
- If API unavailable: queue for later processing

### PDF Assembly Failure (Step 6)
- Log error with full content JSON
- Alert operator
- Do not deliver incomplete book

---

## Performance Optimisation

### Parallel Processing
- Step 1 (location) can run in parallel with loading word banks
- Step 6 (assembly) can begin as soon as text is validated, while images generate
- Preview generation starts immediately after PDF completion

### Caching
- Word banks: loaded once at startup
- Templates: loaded once at startup
- Location research: cached for 24 hours per location

### Image Optimisation
- Images resized server-side before assembly
- JPEG compression for file size
- PNG only for transparency needs

---

## Cost Breakdown

| Step | Service | Estimated Cost |
|------|---------|----------------|
| 1 | Perplexity Sonar | £0.01 |
| 2 | Claude Sonnet | £0.03 |
| 3 | Python (local) | £0.00 |
| 4 | Gemini Imagen | £0.08 |
| 5 | Gemini Vision | £0.02 |
| 6 | Python (local) | £0.00 |
| 7 | Python (local) | £0.00 |
| **Total** | | **~£0.14** |

Buffer for retries and edge cases: £0.15 per book.

---

## Free Tier: Pre-Generated Books

For the free tier (lead magnet):
- 60 pre-generated generic books (10 templates × 6 levels)
- Static PDFs, no pipeline needed
- Child's name replaced with "[Child's Name]" placeholder
- Parents manually write in the name

This eliminates API costs for free users while still demonstrating the product.

---

## Monitoring

Track for each book:
- Total generation time
- Time per step
- Validation retry count
- Image regeneration count
- API error rate
- Cost per book

Alert if:
- Average time exceeds 120 seconds
- Validation retry rate exceeds 20%
- Image consistency check failure rate exceeds 10%
- Cost per book exceeds £0.25
