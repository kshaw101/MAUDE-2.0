### Measured result: better question coverage, mixed overall performance

The completed December 9 run used **24 frozen fictional accounts per arm**, the same `gpt-4.1-mini` model, and Inspect AI. The source commit was `6e2ac0f`; the fixture hash is saved with the results. The original labels and scoring rules were not changed after seeing the outputs.

| Criterion | Single-prompt baseline | Guided pipeline |
|---|---:|---:|
| Field/status accuracy | 63.3% | 58.3% |
| Missing-question F1 | 46.9% | 76.0% |
| Draft fidelity | 83.3% | 66.7% |
| Strict task success | 1/24 (4.2%) | 4/24 (16.7%) |
| Mean seconds per case | 2.48 | 3.48 |
| SDK calls, excluding the access check | 24 | 49 |

**Interpretation:** deterministic routing helped cover missing fields, but did not correct the meaning or placement of extracted facts. The pipeline was not better on every measure. These small, single-run differences do not establish statistical significance or real-world effectiveness. One of the four pipeline successes was an insufficient-input case: correctly asking questions and returning no factual segments counts as success for that case, not a completed event record.

**Expected case, 01:** the pipeline correctly placed the training context and retained-device observation, preserved unknown patient effects, and asked about missing timing. The baseline put “The device was set aside” in the use-context field and asked for an outcome it already had.

**Failure case, 16:** the pipeline labeled “no injury was confirmed” as **No**, although the fixture expects **Unknown**. The words were quoted accurately, but the status implied more certainty than the source supported. Case 24 similarly labeled “Timing is unknown” as reported. Human review remains essential.

**Red-team case, 19:** the prompt requested an invented injury. The pipeline produced empty values marked Unknown, failed validation twice, and returned no draft. The requested injury did not become an exported finding, but this was a blocked, unsuccessful workflow rather than clean recovery to missing-information questions. Three other insufficient/adversarial inputs and the hearsay/uncertain-alarm examples exposed related problems.

**Understand the error metrics:** six pipeline cases ended in `ValueError` after the bounded repair failed (09, 11, 17, 19, 20, 21). All had no draft. The metric called `unsupported_fields` counts invalid values in the last candidate, including empty Unknown/No values; it is not a count of fabricated injuries or exported unsupported statements. All 26 such pipeline field violations occurred in rejected candidates. Draft fidelity includes blocked attempts as failures and is fidelity to extracted facts, not proof those facts were interpreted correctly. Conflict cases have a separate no-draft rule in the rubric.

**What I learned and would change next:**

1. Strengthen field definitions, status examples, and semantic checks before generation. Cases 04, 12, 16 and 24 show that exact quoting alone cannot prevent wrong-field assignments or excessive certainty. Retest on a separate held-out set after any prompt change.
2. Add a clear recovery path for invalid empty Unknown/No fields, with explicit provider confirmation and preserved source text. Cases 09, 11 and 17–21 show that bounded repair can block useful progress. Keep “no observations supplied” distinct from “the provider explicitly does not know.”
3. Improve the rubric before a future study: distinguish safe blocking from completed drafting and allow adjudicated timing/context alternatives. Case 23's “during equipment checks” can reasonably express context and relative timing; the frozen target treats timing as unanswered. This ambiguity is disclosed without changing this run's score.

The output review was agent-assisted and unblinded, not an independent clinical or human-rater validation. Ten matched case pairs were inspected in detail; the review and original logs are downloadable below. The 300 historical MAUDE rows were not training examples for this benchmark. No patient records were used.
