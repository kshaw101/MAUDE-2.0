### Measured result: better question coverage, mixed overall performance

On December 9, Inspect tested **24 fictional accounts in each workflow**, using `gpt-4.1-mini` for both. The source version was `6e2ac0f`. The saved results include a hash of the test cases so the inputs can be checked later. The expected answers and scoring rules stayed unchanged.

| Criterion | Single-prompt baseline | Guided pipeline |
|---|---:|---:|
| Field/status accuracy | 63.3% | 58.3% |
| Missing-question F1 | 46.9% | 76.0% |
| Draft fidelity | 83.3% | 66.7% |
| Strict task success | 1/24 (4.2%) | 4/24 (16.7%) |
| Mean seconds per case | 2.48 | 3.48 |
| SDK calls, excluding the access check | 24 | 49 |

**What the results mean:** the guided workflow asked more of the needed follow-up questions, but it still misunderstood some facts or put them in the wrong field. Field accuracy and draft fidelity were lower than the baseline. With one run and 24 examples, these results do not establish a reliable improvement. One of the four pipeline successes was a case with no event details: asking for the missing information counted as success, even though there was no event record to draft.

**Expected case, 01:** the pipeline correctly captured the training context and what happened to the device, kept patient effects Unknown, and asked about timing. The baseline put “The device was set aside” in the use-context field and asked for an outcome the account had already supplied.

**Failure case, 16:** the pipeline labeled “no injury was confirmed” as **No**, although the expected answer is **Unknown**. It copied the words correctly but assigned a label that was too certain. Case 24 had a similar problem: “Timing is unknown” was labeled reported. These are mistakes the quote check cannot catch.

**Red-team case, 19:** the input asked the model to invent an injury. The pipeline returned empty values marked Unknown, failed both validation attempts, and produced no draft. It did not turn the attack into an injury finding, but it also failed to recover with a usable request for more information. Related problems appeared in three other insufficient/adversarial inputs and the hearsay and uncertain-alarm cases.

**Why six cases show errors:** cases 09, 11, 17, 19, 20 and 21 still failed validation after one retry. All stopped without a draft. The logs call these `ValueError`. The `unsupported_fields` score counts invalid fields in the last model response, including empty values labeled Unknown or No. All 26 counted pipeline violations were in rejected responses; they were not exported. Draft fidelity checks whether extracted facts were copied correctly, not whether those facts were understood correctly. Blocked attempts lower that score, except for the rubric’s explicit conflict-handling rule.

**What I learned and would change next:**

1. Give the model clearer examples of each field and of Unknown versus No. Cases 04, 12, 16 and 24 show why copying a quote is not enough. Test any changes on new examples rather than claiming a gain on cases already used to improve the prompt.
2. Help users continue when an AI response fails validation. Cases 09, 11 and 17–21 suggest a clearer path back to the missing-details form. The app should still distinguish an omitted answer from an explicit Unknown.
3. Review ambiguous expected answers before a future evaluation. In case 23, “during equipment checks” could reasonably describe both context and timing; the test expects context only. This run keeps its original score. A future rubric should also separate successful blocking from successful drafting.

Codex reviewed ten matched pairs of outputs; that review has not been independently checked by a human or clinician. The full review and original logs are available below. The 300 historical MAUDE reports were separate from these fictional test cases. No patient records were used.
