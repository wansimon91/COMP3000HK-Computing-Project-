# PebblePad Update: `Sprint Diary` (Sprint 4) & `CPD Reflection 2`

> 已套用 `humanizer`（v5.0.0）與香港大學生自然平實的英式英文程度。  
> `Sprint 4` 貼進 **`Sprint Diary`**；`CPD Reflection 2` 貼進 **`CPD Reflections`**（字數嚴格 ≤ 250 字）。

---

## Section 1: `Sprint Diary` — Sprint 4 (22/12/2026 – 18/01/2027)

* **Supervisory meeting date:** No formal meeting held (progress updated on PebblePad on 28/12/2026)
* **Work completed:**
  * Finished generating, checking, and standardising the full balanced dataset of 81 real images (9 puzzles in total, 3 puzzles per category, 512x512 PNG, no placeholders left) and updated `dataset/metadata.csv`. The three categories are `ai_glitches` (`AG_P1` distorted hands, `AG_P2` garbled sign text, `AG_P3` distorted-background traffic lights), `unusual_semantics` (`US_P1` animals riding bicycles underwater, `US_P2` robot cooking noodles in a forest, `US_P3` melting ice cream clock on a snowy mountain), and `control_street` (`CS_P1` traffic lights, `CS_P2` bicycles, `CS_P3` pedestrian crosswalks).
  * Reorganised the codebase into shared modules (`src/captcha_core.py` and `src/bot_solvers.py`) so the Streamlit app and bot scripts use the same dataset loader, grading function, and CSV helpers. Added automated unit tests in `tests/test_captcha_core.py`; all 6 tests passed.
  * Updated `app/captcha_app.py` to skip incomplete placeholder puzzles by default and added a per-puzzle breakdown plus an automated bot results table in the Live Results & Analytics tab.
  * Started Sprint 5–6 bot testing early. Installed `ultralytics`, `google-genai`, and `open_clip_torch`, then built `scripts/run_bot_eval.py` and `scripts/plot_bot_results.py`.
  * Ran three local bot evaluations across all 9 puzzles and logged results in `results/bot_trials.csv`:
    * `random_baseline`: 0/9 passed (0.0% bypass rate; 55.6% control, 70.4% AI glitches, 48.2% unusual semantics mean tile accuracy).
    * `yolov8n` (COCO-80): 3/9 passed (33.3% bypass rate; passed `CS_P1`, `CS_P2`, and `AG_P3`; 0/3 passed on `unusual_semantics`).
    * `yolov8s-worldv2` (open-vocabulary vision-language detector): 3/9 passed (33.3% bypass rate; passed `CS_P1`, `CS_P2`, and `AG_P3`; 0/3 passed on `unusual_semantics`; mean tile accuracy dropped to 59.2% on `ai_glitches`).
  * Attempted to run the Google Gemini Vision API via Vertex AI and `gcloud` ADC. One test call on `AG_P1` (`gemini-3-flash-preview`) completed and failed to solve the distorted-hand grid (selected 7 of 9 tiles, 55.6% tile accuracy), after which further calls were blocked by a 403 error requiring a paid billing account in a supported region (Hong Kong is excluded from free-tier AI Studio access). Switched to local open-vocabulary `YOLO-World v2` so full 9-puzzle testing can run offline without billing limits.
  * Generated `docs/bot_comparison_chart.png` comparing all three local bot models by bypass rate and mean tile accuracy.
* **Evidence / Screenshots to attach:**
  * `docs/bot_comparison_chart.png` — Comparison bar charts of Random Baseline, YOLOv8n, and YOLO-World v2 across the three categories.
  * Screenshot of the Streamlit `Live Results & Analytics` tab showing the new `Automated Bot Evaluation Results` table.
  * Screenshot of `python -m unittest discover -s tests -v` showing 6/6 tests passing *(optional)*.
* **Supervisor feedback / actions:**
  * Pending review of the 81-image dataset and early bot evaluation results. Ready to discuss the unexpected `AG_P3` result (distorted backgrounds still passed by both YOLO models because the foreground traffic light stayed clear) with Ivy Wong / Beta Yip.
* **Plan for next sprint (Sprint 5: 19/01/2027 – 01/02/2027):**
  * Run the 3-classmate pilot test using Pilot Test Mode in Streamlit to check clarity scores (replace any puzzle scoring below 3.5/5).
  * Begin recruiting 15–20 volunteer students for the anonymous human experiment in Sprint 7–8.
  * Review whether a cloud-based multimodal LLM (for example via OpenRouter free tier) can be added as an extra comparison against the local detectors.

---

## Section 2: `CPD Reflections` — Reflection 2 of 3 (Strictly ≤ 250 words)

### CPD Reflection 2: Handling API Restrictions and Unexpected Bot Results

Testing automated bots against my 81-image dataset in Sprint 4 taught me two useful lessons about practical troubleshooting and reading experimental data honestly.

First, I planned to use the Google Gemini Vision API through AI Studio and Google Cloud, as stated in my initiation plan. In practice, Hong Kong is blocked from AI Studio, and Vertex AI returned a 403 error requiring a paid billing account in a supported region. Hugging Face downloads also timed out due to 502 server errors. Instead of getting stuck on cloud access issues, I switched to `YOLO-World v2`, an open-vocabulary vision-language model downloaded from GitHub Releases that runs locally on CPU with no API key. Setting up a local fallback made my evaluation reproducible and free of quota limits. Next time I design a project that depends on external APIs, I will test regional access and billing rules during Sprint 0.

Second, my `AG_P3` puzzle (traffic lights on distorted backgrounds) showed an unexpected result. Both `YOLOv8n` and `YOLO-World v2` still solved it with 100% accuracy because the traffic lights in the foreground remained sharp and easy to detect. Meanwhile, all three `unusual_semantics` puzzles blocked both models completely (0/3 passed). Seeing a hypothesis fail taught me to treat surprising results as useful evidence rather than hiding them. I will examine this trade-off directly when comparing bot scores with human pilot feedback.
