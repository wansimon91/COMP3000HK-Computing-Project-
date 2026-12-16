# PebblePad Official Sections: `Sprint Diary` & `CPD Reflections` (COMP3000HK)

> **對齊簡章第 8 頁官方格式**：
> - 不要自己開 `03. Sprint 1-2` 或 `04. Sprint 3-4`（`03.` 是留給 Poster，`04.` 是最終 Portfolio）。
> - 所有兩週進度都要貼進 PebblePad 的 **`Sprint Diary`**（每筆固定包含簡章指定的 5 個欄位）。
> - 反思要貼進 **`CPD Reflections`**（全學年 3 篇，每篇**嚴格 ≤ 250 字**）。
> - 以下英文均已套用 `humanizer` 與**香港大學生自然平實英文程度**，並標出 `新增資料夾` 截圖位置。

---

## Section A: `02. Project Initiation` Checklist (先完成這 3 件小事)
1. Fix the swapped headings and captions for the Sprint Schedule / Gantt Chart and Risk Assessment tables.
2. Paste the refinement additions from `docs/project_initiation_refinements.md` (Refinement Update note, RQ1–RQ3, evaluation metrics, 3 peer-reviewed papers, and GDPR/ethics details).
3. Confirm that **Ivy Wong** and **Beta Yip** have access to your GitHub repository, and push the updated `README.md` (which now lists your project title, vision, and both allocated supervisors as required on Page 7 of the Assignment Brief).

---

## Section B: `Sprint Diary` (Paste into PebblePad Section "Sprint Diary")

### Sprint 1 (10/11/2026 – 23/11/2026)
* **Supervisory meeting date:** No formal meeting held (asynchronous feedback via PebblePad/DLE)
* **Work completed:**
  * Designed the 3-category CAPTCHA dataset structure (`ai_glitches`, `unusual_semantics`, and `control_street`) with a target of 81 images (3 puzzles per category, 9 tiles per 3×3 grid, 3 targets + 6 distractors).
  * Wrote the prompt list and curation rules in `prompts/dataset_prompts.md`. Decided to generate realistic AI distractors that only match part of the prompt in `unusual_semantics` so vision bots cannot cheat by detecting AI image style alone.
  * Defined the ground-truth CSV format (`dataset/metadata.csv`) so both the human testing UI and future bot scripts read from the same file.
* **Supervisor feedback / actions:**
  * Received *Approved, refinement needed* on `02. Project Initiation`. Noted the need to clean up the initiation page (table captions, clearer research questions, stronger academic references) and keep the GitHub `README.md` up to date.
* **Plan for next sprint:**
  * Generate the first batch of real images and prepare placeholder tiles if generation takes longer than expected, so Sprint 3 UI development is not delayed.

---

### Sprint 2 (24/11/2026 – 07/12/2026)
* **Supervisory meeting date:** No formal meeting held
* **Work completed:**
  * Initialised the local Python project structure (`requirements.txt`, `.gitignore`, `dataset/`, `app/`, `scripts/`).
  * Created `scripts/generate_placeholders.py` to generate 27 placeholder tiles and populate `dataset/metadata.csv`, allowing UI development to start without waiting for all 81 real images.
  * Started generating and reviewing initial AI image samples, checking for watermarks and consistent square resolution.
* **Supervisor feedback / actions:**
  * No new feedback during this sprint. Continued working independently on the dataset setup and kept the schedule on track by testing the UI with placeholders first.
* **Plan for next sprint:**
  * Build v1 of the Streamlit 3×3 CAPTCHA testing interface with random tile ordering, automatic timing, and anonymous CSV logging.
  * Finish generating and checking the first full set of 27 real images (`AG_P1`, `US_P1`, `CS_P1`).

---

### Sprint 3 (08/12/2026 – 21/12/2026) — Current Sprint
* **Supervisory meeting date:** No formal meeting held yet (progress updated on PebblePad on 16/12/2026)
* **Work completed:**
  * Set up the local Python virtual environment (`.venv`) and built v1 of `app/captcha_app.py` in Streamlit. The app includes a GDPR consent screen (random 8-character session ID, no personal data), randomised puzzle and tile order (`random.shuffle`), automatic timing (`time.perf_counter()`), immediate CSV logging (`results/human_trials.csv`), Pilot Test Mode (1–5 clarity rating), and a Live Results & Analytics tab.
  * Finished generating, reviewing, and standardising the first 27 real images (`AG_P1`, `US_P1`, `CS_P1`) to 512×512 PNG using `scripts/standardize_images.py`. During manual checks, one image meant for `AG_03` rendered with normal five-fingered hands, so I moved it to `AG_06` as a distractor and regenerated `AG_03`.
  * Decided to keep `control_street` strictly normal street photos so the baseline is not affected, and added warped-background traffic light puzzles to `ai_glitches` (`AG_P3`) as a future direct comparison against `CS_P1`.
  * Ran 7 local test sessions (20 trials logged) to confirm image loading, timing, and analytics charts (85.0% overall pass rate, 17.65 s average time).
  * Refined `02. Project Initiation` with RQ1–RQ3, quantitative metrics, and 3 peer-reviewed papers, and updated `README.md` with project vision and allocated supervisors (Ivy Wong, Beta Yip).
* **Evidence / Screenshots (from `新增資料夾`):**
  * `image.png`, `1.png` — Python `.venv` setup and launching Streamlit locally.
  * `screencapture-localhost-8501-2026-12-15-14_15_59.png` — Early 3×3 layout test with placeholder tiles.
  * `未命名2.png` — Updated GDPR consent screen after loading all 27 real images.
  * `screencapture-localhost-8501-2026-12-16-08_59_33.png`, `screencapture-localhost-8501-2026-12-16-08_58_45.png`, `screencapture-localhost-8501-2026-12-16-08_57_30.png` — Completed 3×3 grids for `AG_P1`, `US_P1`, and `CS_P1`.
  * `screencapture-localhost-8501-2026-12-16-08_59_48.png`, `screencapture-localhost-8501-2026-12-16-09_00_33.png` — End-of-session summary and Live Results & Analytics dashboard.
* **Supervisor feedback / actions:**
  * Pending supervisor review of the refined `02. Project Initiation`, the first 27 real images, and v1 of the Streamlit testing app. Ready to share a demo and discuss next steps with Ivy Wong / Beta Yip.
* **Plan for next sprint (Sprint 4: 22/12/2026 – 18/01/2027):**
  * Push the complete v1 codebase and 27-image dataset to GitHub.
  * Expand the dataset to 60–81 real images (`P2` and `P3` puzzles, including `AG_P3` distorted-background traffic lights).
  * Run the 3-classmate pilot test in Pilot Test Mode and replace any puzzle scoring below 3.5/5 on clarity before starting Sprint 5–6 (Gemini Vision API and YOLOv8 bot scripts).

---

## Section C: `CPD Reflections` — Reflection 1 of 3 (Strictly ≤ 250 words)

> **字數檢查**：以下 Reflection 1 約 **210 words**（完全符合簡章第 8 頁 ≤ 250 字上限），聚焦於「反思學到什麼與如何影響未來做法」，可直接貼進 PebblePad 的 **`CPD Reflections`**。

### CPD Reflection 1: Experimental Fairness and Managing Technical Delays

While building the first 27-image dataset and Streamlit testing app in Sprints 1–3, I learned two practical lessons about research design and software engineering.

First, I realised how easily small shortcuts can break an experiment. At the start, I considered using real stock photos as distractors next to AI-generated targets, and I also thought about adding distorted backgrounds to the `control_street` traffic lights to make them harder. Thinking through how vision models actually work changed my plan. Mixing real and AI styles would let a bot cheat by detecting image style instead of solving the puzzle, and changing `control_street` would ruin my baseline comparison. Keeping `control_street` normal, matching image styles within each grid, and standardising every tile to 512×512 PNG taught me to check for hidden bias before collecting data. Checking each generated image manually also mattered, since one abnormal-hand prompt produced normal fingers and had to be reassigned.

Second, hitting image-generation quota limits delayed my dataset by a week. Instead of letting that block UI development, I generated placeholder tiles matching `metadata.csv` so I could finish and test the Streamlit app in parallel. In future projects, I will always define shared data schemas early so front-end development and data preparation do not block each other.
