# MyPhonicsBooks — Personalisation Layer

> This directive extends the core CLAUDE.md. It defines the personalisation variables that shape each book beyond the child's name and reading level.

## Purpose

Every MyPhonicsBooks story uses the same fixed template structure. Personalisation makes the story feel like the child's world without changing the page count, phonics constraints, or pedagogical structure.

The AI's role is narrow: inject personalisation details into predefined slots within each scene. A human reviews every generated book before it is made available.

---

## Parent Input Form — Extended Fields

These fields are collected alongside the core inputs (name, reading level, story choice) defined in CLAUDE.md.

### Required Fields
| Field | Input Type | Purpose |
|-------|-----------|---------|
| Child's first name | Free text | Main character name |
| Reading level | Parent-friendly selector (6 options) | Phonics phase constraint |

### Optional Personalisation Fields
| Field | Input Type | Options / Notes |
|-------|-----------|-----------------|
| Location | Free text or dropdown | City/town/country — e.g., "London", "Doha", "Manchester", "Lagos" |
| Friend or sibling name | Free text | Secondary character in the story |
| Interests | Multi-select (max 3) | Dinosaurs, Space, Unicorns, Football, Animals, Baking, Nature, Vehicles, Music, Art |
| Pet | Dropdown | Dog, Cat, Rabbit, Fish, Hamster, Bird, No pet |
| Child's appearance | Character builder or photo upload | For illustration consistency — hair colour, skin tone, glasses, hijab, hair style |

If a parent leaves optional fields blank, the system uses neutral defaults that work for any setting.

**Note:** Stories focus on the child and their friend. No parents, guardians, or home adults appear as characters. This keeps the stories universal and the personalisation focused on the child's world.

---

## Location Flavour System

When a parent enters a location, the system loads a flavour profile that adjusts environmental details throughout the story. This does NOT change the story arc, page count, or phonics constraints. It only changes:

- Setting descriptions (2–3 per story)
- Weather and outdoor references
- Background details in illustration briefs
- One or two food or animal references

### Location Flavour Profiles

Each profile defines substitution sets. The story template uses generic placeholders like [OUTDOOR_SETTING], [WEATHER], [ANIMAL], [FOOD] which get replaced by the flavour profile.

**Example profiles:**

#### UK — Urban (London, Birmingham, Manchester, Leeds)
```json
{
  "location_id": "uk_urban",
  "matches": ["London", "Birmingham", "Manchester", "Leeds", "Bristol", "Liverpool", "Sheffield", "Newcastle"],
  "outdoor_settings": ["the park", "the playground", "the high street", "the bus stop"],
  "weather": ["rainy", "cloudy", "sunny", "windy", "chilly"],
  "animals": ["pigeon", "squirrel", "fox", "dog", "cat"],
  "food_references": ["sandwiches", "crisps", "an apple", "fish and chips", "toast"],
  "landmarks": ["a tall red bus", "the corner shop", "the library", "the big clock tower"],
  "home_setting": "a flat with a blue door",
  "illustration_notes": "Brick buildings, green parks with metal fences, grey skies with occasional sun, red buses, zebra crossings."
}
```

#### UK — Rural (Cornwall, Devon, Yorkshire Dales, Lake District)
```json
{
  "location_id": "uk_rural",
  "matches": ["Cornwall", "Devon", "Yorkshire", "Lake District", "Cotswolds", "Norfolk", "Wales countryside"],
  "outdoor_settings": ["the field", "the farm gate", "the village green", "the stream"],
  "weather": ["misty", "sunny", "rainy", "frosty", "breezy"],
  "animals": ["sheep", "cow", "horse", "robin", "hedgehog"],
  "food_references": ["a warm scone", "an apple from the tree", "soup", "bread and butter"],
  "landmarks": ["the old stone wall", "the wooden stile", "the church tower", "the tractor"],
  "home_setting": "a cottage with a garden",
  "illustration_notes": "Rolling green hills, stone walls, thatched or stone cottages, muddy boots by the door, farm animals in background."
}
```

#### Middle East — Gulf (Qatar, UAE, Bahrain, Saudi Arabia, Oman, Kuwait)
```json
{
  "location_id": "gulf",
  "matches": ["Qatar", "Doha", "Dubai", "Abu Dhabi", "Bahrain", "Riyadh", "Jeddah", "Muscat", "Kuwait"],
  "outdoor_settings": ["the corniche", "the park with shade sails", "the desert trail", "the souq"],
  "weather": ["hot and sunny", "warm", "a cool evening breeze", "a sandstorm was coming"],
  "animals": ["falcon", "camel", "gecko", "cat", "hoopoe bird"],
  "food_references": ["dates", "hummus and flatbread", "a cold juice", "machboos"],
  "landmarks": ["the tall glass tower", "the mosque with gold domes", "the dhow boats", "the sand dunes"],
  "home_setting": "a white villa with a palm tree",
  "illustration_notes": "Sandy colours, modern glass buildings, palm trees, bright blue sky, shade structures, sand, white and beige architecture, desert plants."
}
```

#### South Asia (India, Pakistan, Bangladesh, Sri Lanka)
```json
{
  "location_id": "south_asia",
  "matches": ["India", "Mumbai", "Delhi", "Bangalore", "Pakistan", "Lahore", "Karachi", "Bangladesh", "Dhaka", "Sri Lanka", "Colombo"],
  "outdoor_settings": ["the market", "the garden", "the rooftop", "the school yard"],
  "weather": ["hot and humid", "sunny", "the monsoon rain", "a cool morning"],
  "animals": ["monkey", "parrot", "cow", "dog", "peacock"],
  "food_references": ["roti", "rice and dal", "mango", "chai", "samosa"],
  "landmarks": ["the colourful rickshaw", "the temple gate", "the busy road", "the mango tree"],
  "home_setting": "a house with a balcony",
  "illustration_notes": "Vibrant colours, busy streets, tropical plants, colourful buildings, rickshaws, markets with awnings, warm light."
}
```

#### West Africa (Nigeria, Ghana, Kenya, South Africa)
```json
{
  "location_id": "west_africa",
  "matches": ["Nigeria", "Lagos", "Abuja", "Ghana", "Accra", "Kenya", "Nairobi", "South Africa", "Cape Town", "Johannesburg"],
  "outdoor_settings": ["the compound", "the market", "the field", "the school yard"],
  "weather": ["hot and bright", "sunny", "a sudden rain shower", "warm and breezy"],
  "animals": ["lizard", "goat", "chicken", "dog", "butterfly"],
  "food_references": ["jollof rice", "plantain", "puff puff", "groundnuts", "a cold drink"],
  "landmarks": ["the big mango tree", "the painted wall", "the yellow bus", "the market stall"],
  "home_setting": "a house with a veranda",
  "illustration_notes": "Warm earth tones, lush green plants, colourful fabrics, red/laterite ground, compound walls, tropical trees, bright sunlight."
}
```

#### Generic Default (used when no location entered or location not matched)
```json
{
  "location_id": "generic",
  "outdoor_settings": ["the park", "the playground", "the path", "the garden"],
  "weather": ["sunny", "a nice day", "a bit windy", "a cool morning"],
  "animals": ["dog", "cat", "bird", "rabbit", "duck"],
  "food_references": ["a sandwich", "an apple", "a biscuit", "some juice"],
  "landmarks": ["the big tree", "the bench", "the gate", "the shop"],
  "home_setting": "a house with a red door",
  "illustration_notes": "Neutral setting, green park, simple houses, friendly and warm, no culturally specific markers."
}
```

### Adding New Location Profiles

To add a new profile, create a JSON file in `data/location_flavours/` following the structure above. The system matches the parent's location input against the `matches` array (case-insensitive partial match). If no match is found, the generic default is used.

Priority: exact city match > country match > region match > generic.

---

## Story Character Scope

Stories feature only the child and their friend. No parents, guardians, carers, or home adults appear as named characters or have dialogue. Stories begin with the child already out in the world (at the park, at school, on the path) and end with the child heading home or reflecting on the adventure.

This keeps the stories universally relatable regardless of family structure and keeps the AI's generation task focused and simple.

If a story naturally needs an adult (e.g., a shopkeeper, a teacher, a passer-by), they are unnamed and appear briefly: "A kind man at the shop said..." or "The teacher smiled."

### Pet Cameo

If the parent selects a pet, it appears in one scene (usually Scene 1 or Scene 8 — the opening or closing).

- Dog: "[PET_NAME] the dog wagged his tail at the door."
- Cat: "[PET_NAME] the cat was asleep on the mat."
- If no pet: scene plays without animal reference.

The pet is NOT a main character. It is a background detail that makes the child smile.

---

## Illustration Personalisation

### Character Appearance

The child's appearance must be consistent across all 8 story illustrations and the front cover. Options for parent input:

**Skin tone:** Light, Medium, Brown, Dark Brown, Deep (presented as a visual spectrum, not labelled with race)

**Hair:** Short straight, Short curly, Long straight, Long curly, Long braids, Short afro, Hijab, Turban, Bald/shaved

**Hair colour:** Black, Brown, Blonde, Red, Auburn

**Glasses:** Yes / No

**Extras:** Hearing aid, Wheelchair (if selected, character is shown in wheelchair throughout)

This input generates a character description that is prepended to every illustration prompt to ensure consistency.

Example character prompt prefix: "A 7-year-old child with brown skin, short curly black hair, and round glasses. Wearing a green t-shirt. Friendly expression."

### Location-Based Illustration Modifiers

The `illustration_notes` field from the location flavour profile is appended to every scene's illustration brief. This ensures backgrounds, lighting, and environmental details match the child's world.

---

## Sensitivity and Human Review

**Every generated book must be reviewed by a human before it is made available to the parent.** This is non-negotiable for the MVP. Automated generation is the goal for scale, but initial quality assurance requires human eyes.

### Review Checklist
- [ ] All words are decodable at the selected level or listed tricky words
- [ ] Story makes sense and flows naturally
- [ ] No unintended offensive, stereotypical, or insensitive content
- [ ] Character illustrations are consistent across all pages
- [ ] Location flavour is appropriate and not stereotypical
- [ ] Family references match the parent's input (correct pronouns, names, structure)
- [ ] Comprehension questions are answerable from the text
- [ ] Writing worksheet matches the level
- [ ] PDF prints and folds correctly

### Content Guardrails for AI Generation
- No references to violence, weapons, or danger
- No stereotypical depictions of cultures, religions, or family structures
- No gendered assumptions about interests or activities
- No references to family structure, parents, guardians, or home life — stories focus on the child and their friend in the outside world
- Animals are friendly, never threatening
- All adults in stories are kind, helpful, unnamed, and appear only briefly if needed
- Weather events are mild (sunshine, rain, wind) — no extreme weather that could frighten
- No references to illness, death, or loss (these are phonics readers, not emotional literacy books)
- Content reflects Islamic values — stories promote kindness, honesty, responsibility, gratitude, and respect
- No content that contradicts Islamic principles

---

## Data Files to Create

Add these to the project alongside the core CLAUDE.md build:

```
data/
├── location_flavours/
│   ├── uk_urban.json
│   ├── uk_rural.json
│   ├── gulf.json
│   ├── south_asia.json
│   ├── west_africa.json
│   ├── east_asia.json
│   ├── north_america.json
│   ├── europe_western.json
│   ├── australia_nz.json
│   └── generic_default.json
└── character_options.json          # Appearance options for illustration prompts
```

---

## Summary

Personalisation in MyPhonicsBooks operates on four layers:

1. **Name and reading level** (core — defined in CLAUDE.md)
2. **Location flavour** (setting, weather, animals, food, illustration backgrounds)
3. **Character appearance** (consistent illustration across all pages)
4. **Interests and pet** (story flavouring and cameo appearances)

Stories focus on the child and their friend. No family members appear as characters. The story template, page count, phonics constraints, and question format never change. Personalisation fills the predetermined slots. The AI's job stays small. A human reviews every book.

Content reflects Islamic values: kindness, honesty, responsibility, gratitude, and respect.
