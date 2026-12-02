# Device Insight walkthrough — recording plan

Video status: **not recorded**. Target length: about 3 minutes. Use fictional inputs only.

## Preparation

- Start `python -m streamlit run device-insight/provider_app.py` from the repository root.
- Configure/test a real API key privately; collapse setup and keep secrets off camera.
- Open the Project overview once to confirm data/benchmark artifact availability.
- Use a readable browser width, large enough text, and a clean download folder.
- If live API access is unavailable, say “manual demonstration; live AI has not been demonstrated.” Do not substitute canned responses and call them live AI.

## Script

**0:00–0:20 — Problem and audience.** “A provider has observed a suspected device event and needs a factual, reviewable record. Device Insight helps capture the account and identify missing details. It does not diagnose, recommend treatment or submit reports.”

**0:20–0:45 — Device details.** Enter a fictional company/device label or use the unknown path. Show optional lot/batch number. Explain that the historical extract lacks verified model identifiers and that missing lookup results do not block documentation.

**0:45–1:15 — Free-text account.** Choose Device stopped working. Enter: “During a fictional training setup, the pump screen went blank. Patient effects are unknown. The device was set aside.” Point to brief writing guidance. Confirm no identifying information, then explicitly run AI gap detection.

**1:15–1:45 — Check interpretation.** Inspect extracted quotes. Distinguish Unknown from No and skipped details. Answer one factual follow-up, leave another unknown, and optionally correct a misassigned quote. If extraction fails, show that the account remains and the manual path works.

**1:45–2:10 — Draft and export.** Open review, optionally run live AI arrangement, edit the text, and download JSON. Show missing-information labels and non-submission notice. Explain that historical records never supply facts for this event.

**2:10–2:35 — Optional history and traditional ML.** Open historical search and search a supported general term (for example `implant` in the included subset). Show a source ID, narrative and broad matching basis. Apply a learned topic to change the actual search scope. Demonstrate an unmatched term too. Explain that 300 convenience-sampled 2025-file records are not a recent feed; repeated templates limit usefulness.

**2:35–3:00 — Evidence and limitations.** Open Project overview. Show actual ML results and, after running it, the actual 24-case baseline/pipeline benchmark chart and one reviewed failure. If the benchmark is still unrun, state that plainly. Close with the product's boundaries and remaining work, not a claim of clinical readiness.

## Recording checklist

- Problem, intended provider and successful outcome are clear.
- Input, intermediate interaction, correction, output and actual downloaded file are visible.
- Live model usage and manual fallback are labeled honestly.
- Traditional ML changes retrieval scope; it is not presented as a safety score.
- Sources and unavailable dates/model identity are visible.
- At least one uncertainty or no-match state is shown.
- No identifying information or API credentials appear on screen.
- Record a real video, watch it back, add captions if possible, upload to an accessible destination and put the real link/embed in the overview.
- Check public app/video/source links in a signed-out browser before final submission.
