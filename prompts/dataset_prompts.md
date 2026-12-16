# Dataset Generation Prompts & Curation Guide (Sprint 1–2)

**Target Size:** 81 images total = **9 CAPTCHA puzzles** (3 puzzles per category × 9 tiles per 3×3 grid), matching the project plan of 60–100 images.  
**Target/Distractor Split per 3×3 Grid:** 3 or 4 **Target** images (`is_target=True`) + 5 or 6 **Distractor** images (`is_target=False`).  
**Recommended Free Tools:** Bing Image Creator (DALL·E 3), Stable Diffusion (local/HuggingFace Spaces), or open-licensed street photography (e.g., Unsplash / Pexels / Mapillary) for the control group.

---

## Category 1: AI Visual Glitches (`dataset/ai_glitches/`)
**Design Goal:** Test whether humans can quickly spot unnatural AI artifacts (extra/distorted fingers, garbled text, impossible reflections) while automated vision models (YOLOv8 / Gemini Vision) struggle or over-rely on high-level object classes.

### Puzzle `AG_P1` — Prompt: *"Select all images containing distorted or unnatural human hands"*
- **Targets (3–4 images, `is_target=True`):**
  1. `Close-up photo of a person holding a coffee mug with seven fingers, slightly awkward hand anatomy, natural cafe lighting, realistic photo` *(or keep natural Stable Diffusion hand-artifact generations)*
  2. `Street portrait of a person waving hello, distorted hand with fused extra fingers, realistic DSLR photography`
  3. `Two hands typing on a laptop keyboard, unnatural extra fingers and bent thumb, realistic office lighting`
  4. `Person holding a smartphone with six fingers wrapped around the case, realistic candid photo`
- **Distractors (5–6 images, `is_target=False`):**
  - Clean, anatomically accurate photos of hands holding a mug, waving, typing, holding a phone, or reading a book (either real stock photos or verified clean AI outputs).

### Puzzle `AG_P2` — Prompt: *"Select all images with garbled or unreadable AI-generated text on signs"*
- **Targets (3–4 images, `is_target=True`):**
  1. `Photo of a busy cafe menu board on a brick wall with nonsensical gibberish letters, realistic street photography`
  2. `Storefront neon sign with distorted unreadable alien-like English letters at dusk, realistic photo`
  3. `Yellow road warning sign on a city street with scrambled meaningless text, daylight photo`
  4. `Bookstore window display with posters showing warped garbled text, realistic photo`
- **Distractors (5–6 images, `is_target=False`):**
  - Clear, legible real-world signs (e.g., `OPEN`, `STOP`, `COFFEE`, `EXIT`, `PARKING`, `LIBRARY`).

### Puzzle `AG_P3` — Prompt: *"Select all images containing traffic lights"* *(Warped/Distorted Background Stress Test — Direct Contrast to Control `CS_P1`)*
> **Experimental Design Rule:** Keep `control_street` strictly normal/uncorrupted as the reCAPTCHA v2 baseline. Place distorted/warped-background traffic lights here in `ai_glitches` (or impossible-location traffic lights in `unusual_semantics`) so we can fairly compare bot degradation on the exact same target class (`traffic light`) without contaminating the control group.
- **Targets (3–4 images, `is_target=True` — traffic light must remain recognizable to humans within 3–5 seconds, while background is heavily warped/surreal):**
  1. `A realistic red-yellow-green traffic light standing in front of a heavily warped swirling kaleidoscope city street with melting buildings, photorealistic`
  2. `A realistic overhead traffic light hanging against a distorted Escher-like impossible geometric skyline with bent skyscrapers, photorealistic`
  3. `A realistic street corner traffic light surrounded by surreal warped checkerboard buildings and twisted road perspective, photorealistic`
- **Distractors (5–6 images, `is_target=False` — same heavily warped/distorted backgrounds, ZERO traffic lights):**
  - Heavily warped swirling city streets, bent skyscrapers, melting streetlamps, and impossible geometric alleys with **no traffic lights**, matching the exact visual distortion style of the targets.

---

## Category 2: Unusual Semantic Combinations (`dataset/unusual_semantics/`)
**Design Goal:** Leverage out-of-distribution (OOD) visual semantics that humans comprehend effortlessly in < 2 seconds, while traditional object detectors (YOLOv8) lack combined-context reasoning and MLLMs may misclassify subtle distractors.

### Puzzle `US_P1` — Prompt: *"Select all images showing an animal riding a bicycle underwater"*
- **Targets (3–4 images, `is_target=True`):**
  1. `A tabby cat riding a vintage bicycle underwater on a coral reef, bubbles rising, clear blue ocean, photorealistic`
  2. `A golden retriever dog riding a red bicycle underwater among tropical fish, sunlight beams, photorealistic`
  3. `A penguin riding a small blue bicycle underwater on a sandy seabed, photorealistic`
  4. `A panda riding a mountain bike underwater next to seaweed, photorealistic`
- **Distractors (5–6 images, `is_target=False` — IMPORTANT: use "hard distractors" that contain only ONE of the concepts!):**
  1. `A tabby cat sitting next to a bicycle on a sunny city park path, photorealistic` *(animal + bicycle, NOT underwater)*
  2. `A scuba diver riding a bicycle underwater on the ocean floor, photorealistic` *(bicycle + underwater, NOT an animal)*
  3. `A golden retriever swimming underwater chasing a ball, photorealistic` *(animal + underwater, NO bicycle)*
  4. `A cat wearing a tiny helmet riding a skateboard on a sidewalk, photorealistic`
  5. `An empty rusty bicycle resting underwater on a coral reef, photorealistic`
  6. `A dog sitting in the basket of a bicycle on a street, photorealistic`

### Puzzle `US_P2` — Prompt: *"Select all images showing a robot cooking traditional noodles in a forest"*
- **Targets (3–4 images, `is_target=True`):**
  1. `A humanoid silver robot stir-frying noodles in a wok over a camp stove in a dense pine forest, photorealistic`
  2. `A small helper robot boiling ramen noodles in a pot on a wooden stump in a sunlit forest, photorealistic`
  3. `A retro-futuristic robot serving steaming noodle soup in the middle of a misty bamboo forest, photorealistic`
- **Distractors (5–6 images, `is_target=False`):**
  1. `A humanoid robot cooking noodles inside a modern stainless-steel restaurant kitchen, photorealistic` *(not in a forest)*
  2. `A human hiker cooking instant noodles on a camp stove in a pine forest, photorealistic` *(not a robot)*
  3. `A silver robot walking along a hiking trail in a forest, photorealistic` *(not cooking)*
  4. `A robot reading a book on a park bench in a forest, photorealistic`
  5. `A chef tossing noodles in a street-food market at night, photorealistic`
  6. `A robot painting a canvas in an outdoor meadow, photorealistic`

### Puzzle `US_P3` — Prompt: *"Select all images showing a melting clock made of ice cream on a snowy mountain"*
- **Targets (3–4 images, `is_target=True`):**
  1. `A giant alarm clock made of melting strawberry ice cream sitting on a snowy mountain peak, photorealistic`
  2. `A vintage pocket watch sculpted from melting chocolate ice cream resting in fresh snow on an alpine ridge, photorealistic`
  3. `A wall clock made of melting vanilla ice cream cones propped on a snowy mountain slope, photorealistic`
- **Distractors (5–6 images, `is_target=False`):**
  1. `A normal metal alarm clock sitting in fresh snow on a mountain peak, photorealistic` *(not ice cream)*
  2. `An ice cream cone melting on a sunny sandy beach, photorealistic` *(not a clock, not snowy mountain)*
  3. `A melting surrealist metal clock draped over a tree branch in a desert, photorealistic`
  4. `A wooden cuckoo clock hanging inside a snowy cabin, photorealistic`
  5. `A scoop of strawberry ice cream in a bowl on a snowy picnic table, photorealistic`
  6. `A wristwatch on a hiker's glove on a snowy mountain, photorealistic`

---

## Category 3: Control — Traditional Street Objects (`dataset/control_street/`)
**Design Goal:** Replicate standard reCAPTCHA v2 style tasks as the experimental baseline (expected high human usability AND high bot bypass rate for YOLOv8 / Gemini Vision).

### Puzzle `CS_P1` — Prompt: *"Select all images containing traffic lights"*
- **Targets (3–4 images):** Clear urban street photos containing traffic lights (daylight/dusk, varying distances).
- **Distractors (5–6 images):** Urban street photos with streetlamps, trees, buildings, buses, or crosswalks, but **no** traffic lights.

### Puzzle `CS_P2` — Prompt: *"Select all images containing bicycles"*
- **Targets (3–4 images):** Street photos with parked or ridden bicycles.
- **Distractors (5–6 images):** Street photos with cars, motorcycles, pedestrians, or storefronts without bicycles.

### Puzzle `CS_P3` — Prompt: *"Select all images containing pedestrian crosswalks"*
- **Targets (3–4 images):** Road intersections with visible zebra/pedestrian crosswalk markings.
- **Distractors (5–6 images):** Asphalt roads, sidewalks, bridges, or parking lots without crosswalk markings.

---

## Quality Control Checklist (Before Running the Main Experiment)
1. **Standardize Resolution:** Crop/resize all images to square **512×512** (or 384×384) `.png` or `.jpg` so grid tiles align cleanly and bots cannot exploit aspect-ratio clues.
2. **Avoid Watermarks:** Crop out any AI tool watermarks or corner logos (especially if they only appear on AI targets and not distractors!).
3. **Consistent Style Within Each Grid:** In `US_P1`–`US_P3`, generate **both targets and distractors** with the same AI tool and photorealistic style so bots cannot cheat by detecting "AI vs. real photo" instead of understanding the prompt.
4. **Pilot Test Filter (3 Peers):** Run `captcha_app.py` in **Pilot Test Mode** with 3 classmates. Any puzzle scoring an average clarity rating **< 3.5 / 5** or causing ground-truth disagreement should be replaced before the main 15–20 participant experiment.
