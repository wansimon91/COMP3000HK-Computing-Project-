# `02. Project Initiation` — Refinement Additions (HK Student English Level)

> **使用說明**：針對導師給的 `Approved, refinement needed`，這份文稿已套用 `humanizer` 與**香港大學生自然平實的英文程度**，並補上 **3 篇真實可查證的頂尖學術論文**（IEEE COMPSAC 2024、USENIX Security 2023、arXiv 2024）。把以下 4 段加進你的 `02. Project Initiation` 頁面，並順手修好原本顛倒的表格標題與圖說，就能一次把所有常見弱點補齊！

---

## 1. Add at the Top/Bottom: Refinement Note (回應導師回饋的小備註)

> **Refinement Update (16/12/2026):** Updated this page following supervisor feedback (*Approved, refinement needed*). I reorganised the Risk Assessment and Sprint Schedule sections with a visual Gantt chart, added clear research questions and evaluation metrics, expanded the literature review with peer-reviewed papers, and added details on dataset control rules and anonymous GDPR data collection.

---

## 2. Add under Project Vision: Research Questions and Evaluation Metrics

### Research Questions

To guide the experiment and make the results measurable, this project focuses on three research questions:

* **RQ1 (Bot Resistance):** Compared with traditional street-object CAPTCHAs (`control_street`), do AI-generated image CAPTCHAs (`ai_glitches` and `unusual_semantics`) reduce the bypass rate of automated vision bots (YOLOv8 and Google Gemini Vision API)?
* **RQ2 (Human Usability):** Can human users still solve the AI-generated CAPTCHAs with a high pass rate and reasonable completion time compared with traditional street-object CAPTCHAs?
* **RQ3 (Security vs. Usability Trade-off):** Which of the two AI-generated designs (`ai_glitches` or `unusual_semantics`) gives the best balance between blocking vision bots and staying easy for humans to solve?

### Evaluation Metrics

All human and bot tests will be measured using the same set of metrics logged in CSV format:

* **Exact Pass Rate (%):** Percentage of 3×3 puzzles where all target tiles are selected with no wrong tiles. For bots, this is the **Bot Bypass Rate**.
* **Tile Accuracy (%):** Percentage of individual tiles (out of 9) correctly classified as target or non-target in each puzzle.
* **Mean Completion Time (seconds):** Average time taken by human testers to finish one 3×3 puzzle, measured automatically with Python's `time.perf_counter()`.
* **Pilot Clarity Score (1–5):** Collected only during the 3-student pilot test to find and replace puzzles that are too confusing for humans (any puzzle scoring below 3.5/5 will be replaced).

---

## 3. Replace / Expand: Literature Review (加入 3 篇真實學術論文，對齊 8 篇 References)

Traditional image-based CAPTCHAs, such as Google reCAPTCHA v2, ask users to pick common street objects like traffic lights, bicycles, or crosswalks. However, recent computer vision research shows that these puzzles no longer stop automated bots reliably. For example, Plesner, Vontobel and Wattenhofer (2024) used a fine-tuned YOLOv8 object detection model to solve reCAPTCHA v2 visual challenges and achieved a 100% success rate, showing that standard street-object recognition is now easy for modern object detectors. Industry reports also noted the move away from reCAPTCHA towards newer challenges because of rising bot accuracy and privacy concerns (Cloudflare, 2020; Imperva, 2022).

At the same time, Multimodal Large Language Models (MLLMs) can read both text instructions and images together, which makes them much stronger than older single-task bots (OpenAI, 2023). Deng et al. (2024) showed in their *Oedipus* study that LLM-based reasoning agents can solve complex visual and reasoning CAPTCHAs by breaking down the prompt step by step. This means a new image CAPTCHA cannot rely only on standard object labels; it needs visual details or unusual scene combinations that are harder for both object detectors and vision-language models.

However, making CAPTCHAs harder for bots often makes them frustrating for normal users (Dzieza, 2019; Wired, 2023). In a large-scale study of 1,400 participants solving 14,000 modern CAPTCHAs, Searles et al. (2023) found clear differences in solving time and user frustration across CAPTCHA types, and pointed out that difficult challenges can cause real users to give up. Because of this gap between bot resistance and human usability, my project tests two AI-generated image designs (AI visual glitches and unusual semantic combinations) directly against traditional street-object puzzles, measuring both bot bypass rates and human solving performance.

### References (Harvard Style)

* Cloudflare (2020) *Moving from reCAPTCHA to hCaptcha*. Cloudflare Blog. Available at: https://blog.cloudflare.com/moving-from-recaptcha-to-hcaptcha/
* Deng, G., Ou, H., Liu, Y., Zhang, J., Zhang, T. and Liu, Y. (2024) *Oedipus: LLM-enhanced Reasoning CAPTCHA Solver*. arXiv preprint arXiv:2405.07496.
* Dzieza, J. (2019) *Why CAPTCHAs have gotten so difficult*. The Verge. Available at: https://www.theverge.com/2019/2/1/18205610/google-captcha-ai-robot-human-difficult-artificial-intelligence
* Imperva (2022) *Imperva Bad Bot Report*. Imperva Resource Library. Available at: https://www.imperva.com/resources/resource-library/reports/bad-bot-report/
* OpenAI (2023) *GPT-4 Technical Report*. arXiv preprint arXiv:2303.08774.
* Plesner, A., Vontobel, T. and Wattenhofer, R. (2024) 'Breaking reCAPTCHAv2', *2024 IEEE 48th Annual Computers, Software, and Applications Conference (COMPSAC)*. IEEE.
* Searles, A., Nakatsuka, Y., Ozturk, E., Paverd, A., Tsudik, G. and Enkoji, A. (2023) 'An Empirical Study & Evaluation of Modern CAPTCHAs', *32nd USENIX Security Symposium (USENIX Security 23)*. USENIX Association.
* Wired (2023) *Why CAPTCHAs Have Gotten So Difficult*. Wired Magazine. Available at: https://www.wired.com/story/why-captchas-have-gotten-so-difficult/

---

## 4. Add under Methodology / Ethics: Dataset Control & GDPR Compliance

To keep the comparison fair, all images across the three categories are standardised to 512×512 PNG files with no watermarks, so bots cannot guess the answer from image size or file format. The `control_street` category uses only normal street scenes as an uncorrupted baseline, while `unusual_semantics` uses realistic AI-generated distractors that share partial keywords with the prompt so bots cannot cheat by detecting AI style alone.

Before the full experiment with 15–20 volunteer students, a small pilot test with 3 peers will be run using Pilot Test Mode in the Streamlit app to remove any unclear puzzles. In line with University of Plymouth ethical guidelines and GDPR, participation is voluntary and completely anonymous. Every participant sees a consent notice before starting, and the app does not collect names, emails, student IDs, or IP addresses. Only a random 8-character session ID, timestamp, tile selections, accuracy, and solving time in seconds are saved to a local CSV file.
