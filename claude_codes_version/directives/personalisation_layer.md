# Personalisation Layer

> **Core Principle:** Personalisation is layered. Each layer adds specificity. The AI applies layers in order, never contradicting content guardrails.

---

## The 4 Personalisation Layers

### Layer 1: Name + Level (Required)
- Child's first name
- Reading level (1-6)

This is the minimum required for any book. Everything else has sensible defaults.

### Layer 2: Location Flavour (Optional)
- City, town, or region
- Affects setting descriptions, background details, character names

### Layer 3: Character Appearance (Optional)
- Skin tone
- Hair colour/style
- Clothing preferences
- Used in illustration prompts

### Layer 4: Interests + Pet (Optional)
- Up to 3 interests
- Pet name and type (if applicable)
- Affects lost items, story details, flavour text

---

## Location Flavour Profiles

When a parent provides a location, the system applies the appropriate flavour profile. This affects:
- Setting descriptions in the story
- Names of secondary characters
- Background details in illustrations
- Local landmarks and features

### UK Urban Profile

**Example locations:** London, Birmingham, Manchester, Leeds

**Setting vocabulary:**
- park, high street, bus stop, corner shop, playground
- flat, block of flats, terrace, semi
- zebra crossing, double-decker bus, postbox

**Character name pool:**
- Oliver, Amelia, Noah, Isla, Muhammad, Aisha, Jakub, Sofia

**Illustration cues:**
- Red brick buildings
- Green parks with iron railings
- High street shops
- Urban playground equipment

### UK Rural Profile

**Example locations:** Cotswolds, Lake District, Devon, Welsh villages

**Setting vocabulary:**
- village, lane, field, stream, woods
- cottage, farmhouse, stone wall
- tractor, sheep, cows, chickens

**Character name pool:**
- Thomas, Emily, William, Charlotte, Edward, Grace

**Illustration cues:**
- Stone cottages
- Green rolling hills
- Farm animals
- Country lanes with hedgerows

### Gulf States Profile

**Example locations:** Dubai, Doha, Abu Dhabi, Kuwait City

**Setting vocabulary:**
- mall, souq, corniche, beach
- apartment, villa, tower
- palm trees, desert, sea

**Character name pool:**
- Ahmed, Fatima, Yusuf, Mariam, Khalid, Layla

**Illustration cues:**
- Modern architecture
- Palm trees
- Blue skies
- Beach/corniche settings

**Cultural notes:**
- Modest clothing in illustrations
- No dogs as pets (cats, fish, birds acceptable)
- No food/drink during daytime in Ramadan settings

### South Asia Profile

**Example locations:** Karachi, Lahore, Dhaka, Chennai, Mumbai

**Setting vocabulary:**
- market, park, school, masjid, temple
- house, flat, garden
- rickshaw, bus, motorbike

**Character name pool:**
- Aryan, Anaya, Zain, Aisha, Dev, Priya

**Illustration cues:**
- Colourful buildings
- Busy markets
- Green spaces
- Traditional and modern mix

**Cultural notes:**
- Modest clothing
- Respectful depiction of religious sites
- Family-friendly settings

### West Africa Profile

**Example locations:** Lagos, Accra, Dakar

**Setting vocabulary:**
- market, beach, compound, school
- house, flat, courtyard
- taxi, bus, motorbike

**Character name pool:**
- Kofi, Amara, Kwame, Nneka, Yusuf, Aisha

**Illustration cues:**
- Vibrant colours
- Market scenes
- Coastal settings
- Traditional and modern architecture

---

## Content Guardrails

### Stories focus on the child and their friend ONLY

**DO:**
- Feature the named child as the protagonist
- Include a friend character (named or generic)
- Show children solving problems together
- Show children helping others

**DO NOT:**
- Include parents, guardians, or home adults as characters
- Reference family structure
- Show children at home with family
- Include "mum", "dad", "parents", "guardian" in story text

### Islamic Values Alignment

Stories should naturally reflect:
- **Kindness** — Helping others, sharing, caring
- **Honesty** — Telling the truth, being trustworthy
- **Responsibility** — Looking after things, doing the right thing
- **Gratitude** — Saying thank you, appreciating help
- **Respect** — Being polite, treating others well

Stories must NOT include:
- Violence or weapons
- Illness, death, or loss
- Supernatural elements (ghosts, witches, magic spells)
- Deception rewarded
- Unkind behaviour without consequence
- Any content contradicting Islamic principles

### Adults in Stories

If an adult must appear (shopkeeper, teacher, librarian):
- They are **unnamed** — "the shopkeeper" not "Mr. Jones"
- They appear **briefly** — one scene maximum
- They are **helpful but not central** — the child is the hero
- They have **no relationship** to the child — not family

### Family Day Template Exception

The "Family Day" template is the ONLY template that may reference family. However:
- Family members are NOT named characters
- Story focuses on what the CHILD does and sees
- Example: "It was a sunny day. [NAME] went to the beach. [NAME] saw a big shell." — not "Mum took [NAME] to the beach."

---

## Character Appearance Options

Parents may optionally specify:

### Skin Tone
- Light
- Medium
- Dark
- (If not specified: medium as default)

### Hair
- Black, brown, blonde, red, auburn
- Straight, wavy, curly, coily
- Short, medium, long
- Hijab (for girls, if specified)

### Clothing Style
- Casual (t-shirt, jeans)
- Smart (shirt, dress)
- Traditional (cultural attire)
- Sporty (sports kit)

These feed directly into illustration prompts for Gemini.

---

## Interest-to-Content Mapping

| Interest | Lost Item (Lost Thing template) | Story flavour |
|----------|--------------------------------|---------------|
| Dinosaurs | Toy dinosaur | Dinosaur facts, fossil references |
| Space | Shiny rocket toy | Star gazing, planet references |
| Unicorns | Soft unicorn toy | Rainbow colours, sparkle details |
| Football | Red football boot | Kicking, scoring, team play |
| Animals | Small stuffed rabbit | Animal sounds, nature settings |
| Baking | Little baking book | Kitchen smells, cake references |
| Nature | Bug jar with lid | Trees, flowers, insects |
| Vehicles | Blue toy car | Wheels, engines, journeys |
| Music | Small drum | Sounds, rhythms, instruments |
| Art | Set of crayons | Colours, drawing, creating |

---

## Pet Integration

If a pet is specified:
- Pet may appear in illustrations
- Pet may be mentioned in story text (where natural)
- Pet name is used if provided
- Pet does not become a central character (child + friend remain focus)

**Permitted pet types:**
- Cat
- Fish
- Bird
- Rabbit
- Hamster
- Turtle

**Not permitted:**
- Dogs (cultural sensitivity for some regions)
- Exotic animals
- Fantasy creatures

---

## Default Values

If parent provides no optional information:

| Field | Default |
|-------|---------|
| Location | "the park" |
| Friend name | Generated name appropriate to location profile |
| Character appearance | Medium skin, brown hair, casual clothing |
| Interests | None specified — generic story flavour |
| Pet | None |

---

## Personalisation in Practice

**Input:**
```json
{
  "child_name": "Fatima",
  "level": 3,
  "location": "Doha",
  "interests": ["unicorns", "art"],
  "friend_name": "Layla",
  "appearance": {
    "skin_tone": "medium",
    "hair": "black, long, hijab",
    "clothing": "smart"
  }
}
```

**Layer 1 applied:** Book is for "Fatima" at Level 3 (Leaf Green, longer sounds)

**Layer 2 applied:** Gulf States profile — corniche setting, palm trees, modern buildings

**Layer 3 applied:** Illustration prompts include "girl wearing hijab, black hair, smart dress"

**Layer 4 applied:** Lost item = "soft unicorn toy", story includes "rainbow colours" and "crayons" references

**Result:** A story about Fatima and Layla finding a unicorn toy at the corniche in Doha, illustrated with culturally appropriate details.