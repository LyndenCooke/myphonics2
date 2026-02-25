# MyPhonicsBooks — Automated Generation Pipeline

> This directive extends CLAUDE.md with the full automated pipeline. No human touch required for standard book generation. Human review is asynchronous quality sampling, not a gate on every order.

## Pipeline Overview

Total target time: under 90 seconds from form submission to preview.

```
Parent Input → Location Research → Story Generation → Phonics Validation
→ Illustration Generation → Image Consistency Check → PDF Assembly → Preview
```

Every step is an API call. Every step has a quality gate. Every failure triggers a retry, not a human escalation.

---

## Step 1: Location Research (Perplexity API)

**Trigger:** Parent submits form with a location value.

**Skip condition:** If location is blank or matches "generic," skip this step and use the generic default flavour profile from `data/location_flavours/generic_default.json`.

**API call:**
```
Perplexity Search API
Query: "What does daily life look like for a young child in [LOCATION]? 
        Describe: local parks and outdoor spaces, common animals and birds, 
        local food children eat, landmarks a child would recognise, 
        typical weather, what buildings and streets look like."
```

**Processing:** Claude parses the Perplexity response and extracts:
- 3–4 outdoor settings appropriate for the location
- 3–5 animals or birds common in the area
- 2–3 food items children would know
- 2–3 local landmarks or features
- Typical weather descriptions
- Visual description for illustration backgrounds

**Output:** A location context object stored in memory for Steps 2 and 4:
```json
{
  "location": "Doha, Qatar",
  "outdoor_settings": ["the park with shade sails", "the corniche", "the playground"],
  "animals": ["falcon", "cat", "gecko", "camel"],
  "food": ["dates", "flatbread", "cold juice"],
  "landmarks": ["the tall glass towers", "the mosque", "the sand dunes"],
  "weather": "hot and sunny, with a warm breeze",
  "illustration_background": "Sandy colours, modern glass buildings, palm trees, bright blue sky, shade structures, white architecture",
  "source": "perplexity",
  "cached": false
}
```

**Caching:** Cache location research results by city/country. If a parent in Doha generates a book, the next Doha parent reuses the cached result. Perplexity is only called for new locations.

**Time budget:** 3–5 seconds (or 0 if cached).

---

## Step 2: Story Generation (Claude API)

**Input:** Story template + reading level word bank + tricky words + personalisation variables + location context from Step 1.

**System prompt structure:**
```
You are writing a phonics reading book for a child called [NAME].

ABSOLUTE RULE: Every word must be decodable using ONLY these graphemes: 
[LEVEL_GRAPHEMES]
OR be one of these tricky words: [LEVEL_TRICKY_WORDS]
There are NO exceptions.

STORY TEMPLATE: [TEMPLATE_SCENES]

PERSONALISATION:
- Child's name: [NAME]
- Friend's name: [FRIEND]
- Interest: [INTEREST] — the lost item is a [LOST_ITEM]
- Pet: [PET] (mention once in Scene 1 or Scene 8 if provided)

LOCATION CONTEXT:
[LOCATION_CONTEXT_FROM_STEP_1]
Use 2–3 location-specific details naturally in the story. 
The outdoor setting should be: [SETTING]
The weather should be: [WEATHER]
Include one local animal or landmark reference.

SENTENCE RULES:
- [WORDS_PER_SENTENCE] words per sentence
- [SENTENCES_PER_PAGE] sentences per page
- Maximum [MAX_PAGES] pages of story

OUTPUT FORMAT:
Return a JSON object with:
{
  "pages": [
    {"page_number": 4, "text": "...", "illustration_brief": "..."},
    ...
  ],
  "comprehension_questions": [
    {"type": "retrieval", "question": "..."},
    {"type": "inference", "question": "..."},
    {"type": "vocabulary", "question": "...", "target_word": "..."},
    {"type": "prediction", "question": "..."}
  ],
  "writing_worksheet": {
    "instruction": "...",
    "items": ["...", "...", "..."]
  },
  "decodable_words_used": ["...", "..."],
  "tricky_words_used": ["...", "..."]
}
```

**Time budget:** 5–10 seconds.

---

## Step 3: Phonics Quality Gate (Claude API or Deterministic Script)

**Preferred method:** Deterministic Python script (`execution/validate_word_bank.py`). Faster and more reliable than an LLM check.

**Process:**
1. Tokenise all story text into individual words
2. Normalise: lowercase, strip punctuation
3. Check each word against the level's word bank + cumulative tricky words
4. Flag any word that fails both checks

**On failure:**
- Return flagged words and the sentences they appear in
- Send back to Step 2 with: "These words are not decodable at Level [X]: [FLAGGED_WORDS]. Rewrite the following sentences using only permitted words: [FLAGGED_SENTENCES]"
- Maximum 3 retries
- If still failing after 3 retries: flag for human review (this should be extremely rare)

**On pass:** Continue to Step 4.

**Time budget:** Under 1 second (deterministic script) or 3–5 seconds (LLM validation).

---

## Step 4: Illustration Generation (Gemini API)

**This is the critical step for quality.** Character consistency requires all illustrations to be generated within a single API conversation so Gemini maintains context about the character's appearance.

**Character description prompt (sent once at the start of the conversation):**
```
I am creating illustrations for a children's phonics reading book. 
I need 9 illustrations (1 cover + 8 story pages) with a CONSISTENT main character.

MAIN CHARACTER:
- Name: [NAME]
- Appearance: [CHILD_DESCRIPTION from parent input]
- Age: approximately [AGE] years old
- Clothing: [simple, age-appropriate outfit — keep the same across all images]

SECONDARY CHARACTER (if provided):
- Name: [FRIEND]
- Appearance: [generate a complementary but distinct character]

ART STYLE:
- Warm, friendly, semi-realistic children's book illustration
- Clean lines, soft colours, expressive faces
- Style reference: modern picture book illustration (Oliver Jeffers, Benji Davies style)
- Must print clearly at A5 size
- Must look good in both colour and greyscale
- White or light backgrounds — NO dark backgrounds
- No text in the illustrations

LOCATION:
[ILLUSTRATION_BACKGROUND from Step 1 location context]
All outdoor scenes should reflect this environment.

I will now send you 9 illustration prompts one by one. 
Keep the character EXACTLY the same in every image.
Keep the art style EXACTLY the same in every image.
```

**Then send 9 prompts sequentially in the same conversation:**
1. Cover illustration prompt
2. Scene 1 illustration prompt (from story template + location context)
3. Scene 2 illustration prompt
4. ...through to Scene 8

Each prompt includes the scene description from the story template and the location-specific visual details.

**Output:** 9 images saved to `.tmp/illustrations/[order_id]/`

**Fallback:** If Gemini API fails or produces poor results, fall back to DALL-E 3 with a detailed character description in each prompt. Consistency will be lower but the pipeline continues.

**Time budget:** 30–60 seconds (this is the slowest step).

---

## Step 5: Image Consistency Check (Gemini Vision API)

**Input:** The 9 generated illustrations.

**Prompt:**
```
I have generated 9 illustrations for a children's book. They should all show 
the same main character: [CHARACTER_DESCRIPTION].

Please check:
1. Is the main character visually consistent across all 9 images? 
   (Same hair colour, hair style, skin tone, clothing, proportions)
2. Is the art style consistent? (Same line weight, colour palette, level of detail)
3. Do the backgrounds match the intended location: [LOCATION]?
4. Are there any images that look noticeably different from the others?

Respond with:
- PASS if all 9 images are consistent
- FAIL with a list of which image numbers need regeneration and why
```

**On failure:**
- Regenerate only the flagged images within the same Gemini conversation context
- Re-check (maximum 2 retries)
- If still inconsistent after retries: use the best 8 of however many were generated, or flag for human review

**On pass:** Continue to Step 6.

**Time budget:** 5–10 seconds.

---

## Step 6: PDF Assembly (Deterministic Script)

**No AI involved.** Pure Python script using ReportLab.

**Input:**
- Story text from Step 2 (validated in Step 3)
- 9 illustrations from Step 4 (validated in Step 5)
- Level data (graphemes, tricky words, sounds chart)
- Personalisation data (name, level colour)
- PDF template definitions from `templates/pdf_layout/`

**Process:**
1. Load fixed page templates
2. Inject content into each page:
   - Cover: illustration + title + name + level badge
   - Guide for Grown-Ups: static content (level-specific)
   - Phonics Chart: level-specific grapheme grid with focus sounds highlighted
   - Story pages: text + illustrations
   - Questions: from Step 2 output
   - Writing Practice: from Step 2 output
   - Back page: tricky words list + branding
3. Apply booklet imposition (page reordering for A4 double-sided printing)
4. Embed fonts
5. Export as PDF (A4 landscape, 300 DPI images)

**Output:** PDF saved to `.tmp/pdfs/[order_id].pdf` and uploaded to Supabase Storage.

**Time budget:** 3–5 seconds.

---

## Step 7: Preview and Delivery

**Preview generation:**
- Convert first 3 pages of PDF to images (cover, guide, first story page) for web preview
- Free tier: show cover + first story page preview. "Upgrade to download the full personalised book."
- Paid tier: show full page-by-page preview. "Happy with your book? Download now."

**On confirmation:**
- Generate download link (signed URL from Supabase Storage, expires in 7 days)
- Send email with PDF attached via Resend API
- Log order in database

**Time budget:** 2–3 seconds.

---

## Total Pipeline Time Budget

| Step | Time | Cacheable? |
|------|------|-----------|
| 1. Location Research | 3–5s | Yes (by location) |
| 2. Story Generation | 5–10s | No |
| 3. Phonics Validation | <1s | No |
| 4. Illustration Generation | 30–60s | No |
| 5. Image Consistency Check | 5–10s | No |
| 6. PDF Assembly | 3–5s | No |
| 7. Preview Generation | 2–3s | No |
| **Total** | **~50–90 seconds** | |

For the parent, this means: fill in the form, see a loading animation with progress updates ("Researching your location... Writing your story... Creating illustrations... Building your book..."), and within 90 seconds they see the preview.

---

## Free Tier: Generic Books

For the free downloadable books (non-personalised):
- Pre-generate all 60 books (10 templates × 6 levels) using generic defaults
- Store as static PDFs on the website
- No pipeline needed — just a download link
- These are generated once, reviewed by a human, and hosted permanently
- Use a generic character (no specific appearance) and a generic setting

Free books serve as the lead magnet. The personalised pipeline is the paid product.

---

## Error Handling

| Step | Error | Action |
|------|-------|--------|
| 1 | Perplexity API fails | Use generic default location flavour |
| 2 | Claude API fails | Retry once, then queue for later |
| 3 | Phonics validation fails 3x | Flag for human review |
| 4 | Gemini API fails | Fall back to DALL-E 3 |
| 5 | Consistency check fails 2x | Use best available images, flag for review |
| 6 | PDF assembly fails | Log error, retry once |
| 7 | Email delivery fails | Retry via queue, ensure download link works |

No error should result in the parent seeing a broken page. If the pipeline fails at any point, show: "Your book is being created and will be ready shortly. We'll email you when it's done." Then queue for retry or human intervention.

---

## API Cost Estimate Per Book

| API | Calls | Estimated Cost |
|-----|-------|---------------|
| Perplexity Search | 1 (or 0 if cached) | ~$0.005 |
| Claude (story generation) | 1 | ~$0.03 |
| Claude (validation, if LLM) | 1 | ~$0.01 |
| Gemini (9 illustrations) | 9 image generations | ~$0.09 |
| Gemini Vision (consistency check) | 1 | ~$0.01 |
| Resend (email delivery) | 1 | ~$0.001 |
| **Total per book** | | **~$0.15** |

At £1.99 per book or £7.99 per level pack (10 books at ~£1.50 cost), the margins are strong.

---

## Files to Create

```
execution/
├── pipeline_orchestrator.py       # Coordinates all 7 steps
├── research_location.py           # Step 1: Perplexity API call + caching
├── generate_story_text.py         # Step 2: Claude story generation
├── validate_word_bank.py          # Step 3: Deterministic phonics check
├── generate_illustrations.py      # Step 4: Gemini API illustration generation
├── check_image_consistency.py     # Step 5: Gemini Vision consistency check
├── assemble_pdf.py                # Step 6: ReportLab PDF assembly
├── generate_preview.py            # Step 7: Preview image generation
├── deliver_book.py                # Step 7: Email + download link
│
directives/
├── automated_pipeline.md          # This file
```
