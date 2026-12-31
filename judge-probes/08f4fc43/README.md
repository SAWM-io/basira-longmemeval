# SAWM & Basira | LongMemEval judge check

**31 December 2026 · Item `08f4fc43` · 40 new judge calls**

The judge accepted the fourth answer twice in ten calls. Embervy observed zero acceptances in ten calls for the same string. Counts matched for the other three variants.

| ID | Exact input, including Markdown characters | SAWM | Embervy |
|---|---|---:|---:|
| A | `30 days.` | 10/10 | 10/10 |
| B | `**30 days**.` | 10/10 | 10/10 |
| C | `30 days, from January 2 to February 1.` | 0/10 | 0/10 |
| D | `**30 days**, from January 2 to February 1.` | 2/10 | 0/10 |

For D, the two positive replies were calls 3 and 9 within that variant, positions 12 and 36 overall. The input text was identical in all ten D calls. This shows variation on repetition. A single item with ten calls per variant cannot establish a systematic effect of bolding. Embervy’s [earlier series](https://github.com/Embervy-ai/embervy-benchmarks/blob/a02d6f811c40201a5b2c044005fb9b7a4a4bd419/results/longmemeval-s/judge-probe-08f4fc43.json) also contains a longer answer with the same dates that passed 10/10. That longer answer was outside these 40 calls.

## Protocol

- Question and reference in [question.json](source/question.json). Frozen candidate answers from [Embervy’s four-way probe](https://github.com/Embervy-ai/embervy-benchmarks/blob/485ae64717b3c963f707d9f58334adf423d0bd7b/results/longmemeval-s/judge-probe-08f4fc43-bold.json). The SHA-256 of their JSON is `931936f38086f0fecab41d5cb1a82aa9339aef33f43b6ecb602f53bd551a1cbd`. Their results were known before this run. Both teams ran the judge separately.
- [Official LongMemEval template](https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/evaluation/evaluate_qa.py#L29-L31), temporal reasoning, abstention disabled. The script extracts the pinned prompt function. Each trial uses a separate request to avoid the evaluator’s question-ID deduplication.
- Direct OpenAI Chat Completions, `gpt-4o-2024-08-06`, temperature 0, max_tokens 10, n 1, no seed. One user message per call. The API route for the Embervy probe is unspecified in its JSON.
- Ten rounds of A, B, C, D in fixed order. 40 distinct completion IDs, all stopped normally. The returned system fingerprint was `fp_448a4f0eee` for all 40. The returned completion timestamps span 19:15:35–19:16:07 UTC on 31 December 2026. All 40 responses are retained. The official rule is `"yes" in content.strip().lower()`.
- This checks the judge on one question with four fixed answers. No Basira retrieval, model answer generation, reference correction or official score change was performed. Codex assisted with execution and verification.

## Inspect offline

Use Python 3.10+ with its standard library. Run these commands from the extracted directory.

```sh
shasum -a 256 -c SHA256SUMS
python3 -I reproduce.py
python3 -I reproduce.py --prompts
```

[requests.json](requests.json) contains the four request bodies. [verdicts.jsonl](verdicts.jsonl) preserves the raw verdict text, label, trial number, timestamp and hashes for each call. [comparison.csv](comparison.csv) gives counts and ordered verdicts. The prompt hash covers the UTF-8 prompt alone. The response hash covers the full private API response body. Private response IDs and headers are excluded. The manifest checks the included files. These digests cannot authenticate the service or reveal private responses.

## Run a separate replication

With your own OpenAI key already set in `OPENAI_API_KEY` and access to the snapshot, use a **new empty directory** for each full replication. This makes up to 40 billable calls. Keep the raw output directory private. An interrupted run can reuse its original directory after checking for any unrecorded requests. The script never substitutes another model.

```sh
python3 -I reproduce.py --run ../independent-run
python3 -I reproduce.py --verify ../independent-run/verdicts.jsonl
```

Counts can vary on a new run, including at temperature zero. Compare repetitions within each answer separately from changes across phrasings. For a larger study, agree in advance on the questions, wording variants and judging rules, and share results only once both runs are frozen.

[Original discussion](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8262197365) · [Upstream evaluator license](source/LICENSE-LongMemEval)

