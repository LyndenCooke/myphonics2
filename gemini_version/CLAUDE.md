# MyPhonicsBooks — Personalised Print-at-Home Reading Books

> Mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md.

## What MyPhonicsBooks Does

Parents enter their child's name, interests, and reading level. The system generates a personalised, phonics-structured reading book as a print-ready PDF. The parent prints it at home on A4 paper, folds it in half, staples the spine, and their child has a real book — starring themselves, constrained to their exact phonics level.

The problem: Parents want to support their child's reading at home but don't know how. Generic books aren't matched to their child's phonics level. Personalised books are expensive hardbacks that take weeks to arrive and have no educational structure.

The product: A web app where parents generate custom reading books matched to their child's phonics ability, personalised with their name, interests, and world — delivered instantly as a printable PDF.

---

## Core Architecture: Template-First

**The PDF template is designed once. The AI fills 25 variable slots. A script injects content and outputs a PDF.**

MyPhonicsBooks does NOT generate books from scratch each time. The AI's job is constrained: personalise the variables, generate decodable text within strict phonics rules, and produce illustrations. Everything else — layout, page count, structure, question format — is fixed.

## Operating Principles

- **The template is the product. The AI fills slots. Design decisions live in the template, not in the AI.**
- Phonics word bank enforcement is non-negotiable and validated deterministically.
- AI is constrained to personalisation only — not structural decisions.

---

## The Fixed Book Structure

Every book is exactly 16 pages. The layout is A4 landscape, printed double-sided, folded in half to create an A5 booklet. Pages are ordered for booklet printing (imposition handled by the PDF assembly script).

- Page 1: Front cover
- Page 2: Guide for Grown-Ups
- Page 3: Phonics Chart (sounds for this level)
- Pages 4–11: Story (8 pages, image top 60%, text bottom 40%)
- Page 12: Green words (decodable words from the story)
- Page 13: Red words (tricky words from the story)
- Page 14: Questions to Talk About
- Page 15: Writing Practice (trace at L1-2, write words at L3-4, sentences at L5-6)
- Page 16: Back cover (tricky words summary + branding)

---

## Multi-Step Automated Pipeline

Target: under 90 seconds from form to preview. Cost: ~£0.15 per book.

1. **Parent Input:** Web form capturing variables.
2. **Location Research (Perplexity):** Scrapes local environmental details for the setting.
3. **Story Generation (Claude):** Generates decodable text filling story templates.
4. **Phonics Validation (Deterministic):** Quality gate. Hard fails if non-decodable words are used.
5. **Illustration Generation (Gemini):** Single conversation for character consistency. 9 images generated sequentially.
6. **Image Consistency Check (Gemini Vision):** Validates the character looks identical across outputs.
7. **PDF Assembly (WeasyPrint/Playwright):** HTML-to-PDF deterministic layout rendering.

---

## Content Guardrails

- Stories focus on the child and their friend ONLY. No parents, guardians, or home adults as characters.
- Content reflects Islamic values: kindness, honesty, responsibility, gratitude, respect.
- No content that contradicts Islamic principles.
- No references to family structure.
- If an adult must appear (shopkeeper, teacher), they are unnamed and brief.
- No violence, weapons, illness, death, or loss.
- No stereotypical depictions.
- British English throughout. Colour not color. Mum not mom (but mum does not appear as a character).
