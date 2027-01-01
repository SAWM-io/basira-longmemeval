# Basira and shmem on LongMemEval-S

On the same 500 questions with Claude Opus 5.6, **Basira answered 496 correctly (99.2%)**. [shmem reported 492 (98.4%)](https://github.com/second-moment-ai/shmem/blob/b984ab84dc6b45318f15d47c76874b927a153b40/benchmarks/results/lme_s_2026_12_pipeline/claude-opus-5-6.json). Basira supplied an estimated **40.37% fewer input tokens** across the 500 questions. Its input was shorter on 455 of them.

This is a SAWM evaluation dated 1 January 2027. We ran Basira and used shmem’s published verdicts. The two runs differ in their temporal instructions. We reconstructed shmem’s input locally to estimate volume.

[500 rows](questions.csv) · [Summary JSON](summary.json) · [Offline verification](#verify-the-totals) · [Résumé français](#résumé-français)

## How much text reached the reader?

![Estimated input tokens with o200k_base. Basira 13,943,546, reconstructed shmem 23,384,499.](input-tokens.svg)

We counted the formatted passages, task instructions and question with the same tokenizer, `o200k_base`. We excluded the system message, outputs and grading. The reduction is the difference between the two totals divided by the shmem total. This comparison measures input length. It cannot establish a percentage reduction in Claude billing, latency or energy.

| Counting method | Questions | Basira | shmem estimate | Fewer tokens | Reduction |
|---|---:|---:|---:|---:|---:|
| Each run’s question template | 500 | 13,943,546 | 23,384,499 | 9,440,953 | **40.37%** |
| Same template for both inputs | 500 | 13,943,546 | 23,380,368 | 9,436,822 | **40.36%** |
| Only shmem contexts matching the published byte length | 404 | 11,416,742 | 18,879,699 | 7,462,957 | **39.53%** |

**Why the estimate is useful.** Replacing the chronology instructions on the shmem side with ours changes the total by only 4,131 tokens. This second row is a counting check. No shmem answers were regenerated or rescored.

**Where the estimate is uncertain.** We ran the [pinned shmem retrieval pipeline](https://github.com/second-moment-ai/shmem/tree/b984ab84dc6b45318f15d47c76874b927a153b40/benchmarks) locally on the full histories, using its own passage budget and context formatter. The number of passages matched the published results on all 500 questions. The UTF-8 byte length matched on 404 and differed on 96. Equal lengths do not prove identical text. The last row uses the original templates and only the 404 matching lengths.

Claude Code recorded 22,391,539 input tokens for the Basira reader under its own accounting. The shmem results file lacks a comparable provider counter. Mixing that counter with a local tokenizer estimate would give a misleading ratio.

## Where the scores differ

| Category | Questions | Basira · Opus 5.6 | shmem · Opus 5.6 |
|---|---:|---:|---:|
| Temporal reasoning | 133 | 132 | 130 |
| Multiple conversations | 133 | 131 | 129 |
| Knowledge updates | 78 | 78 | 78 |
| User statements | 70 | 70 | 69 |
| Assistant statements | 56 | 56 | 56 |
| Preferences | 30 | 29 | 30 |
| **Total** | **500** | **496** | **492** |

Both systems passed 491 questions and missed three. Basira alone passed five and shmem alone passed one. The paired difference is inconclusive (two sided exact McNemar test, p = 0.21875). One published shmem answer was empty. Excluding that question from both sides gives 495/499 and 492/499 respectively.

Both missed `370a8ff4`. The two dates are 81 days apart, while the reference expects 15 weeks. We retained both verdicts. Basira’s other misses were `75f70248`, `gpt4_2f8be40d` and `d851d5ba`.

For context, [shmem with Claude Fable 5.2](https://github.com/second-moment-ai/shmem/blob/b984ab84dc6b45318f15d47c76874b927a153b40/benchmarks/results/lme_s_2026_12_pipeline/claude-fable-5-2.json) also scored 496/500. That result uses a different reader.

## What we ran

* **Corpus.** [LongMemEval-S cleaned](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned), 500 questions. The Basira team has used this corpus for tuning. An independent evaluation on unseen questions is still needed.
* **Recall.** Basira selected passages adaptively from archived retrieval rankings. The experiment evaluates the resulting contexts. It does not measure the current production API end to end.
* **Reader.** We fixed the per-category instructions before running all 500 questions again with Claude Opus 5.6 at medium effort and a 4,096 token output limit. A pilot produced ten refusals using the [original temporal template](https://github.com/second-moment-ai/shmem/blob/b984ab84dc6b45318f15d47c76874b927a153b40/internal/qa/prompt.go#L154-L167). All 133 temporal questions in this run requested only a final answer using the event dates and timestamps. All 500 responses were fresh, with zero refusals. We did not select the better of multiple attempts.
* **Grading.** We followed [shmem’s whole reply scoring approach](https://github.com/second-moment-ai/shmem/blob/b984ab84dc6b45318f15d47c76874b927a153b40/benchmarks/benchmarks_page/head.md). Citation markers were removed. Normalized exact matches passed directly (101). Claude Sonnet 5 at high effort evaluated the other 399 with a 1,024 token output limit. shmem’s model effort settings were not independently verified.
* **Earlier Basira score.** The [published v3 reference](../../README.md#résultats) used Opus 5.5 and two GPT-4o passes on the same answers. The 98.4% and 98.6% results with up to 320 memories remain a separate series.

## Verify the totals

From the repository root, run the following command with Python 3.9 or newer. It requires no network, API key or third party package.

```sh
python3 -I comparisons/shmem/verify.py
```

To also check the public shmem grades and byte lengths, download the two linked JSON files at revision `b984ab84dc6b45318f15d47c76874b927a153b40` and supply their paths. The script checks their SHA-256 digests before comparing rows.

```sh
python3 -I comparisons/shmem/verify.py --opus claude-opus-5-6.json --fable claude-fable-5-2.json
```

In [questions.csv](questions.csv), the three model columns use 1 for a pass and 0 for a miss. `basira_grading` records the grading route. `shmem_opus_empty` flags a missing answer. The next three columns count local input tokens. The final two columns compare the published and locally reconstructed shmem context lengths in bytes.

The script checks totals, per-category scores, paired outcomes and sensitivity calculations from the released rows. It cannot regenerate answers or retokenize the underlying conversations. This release contains verdicts and lengths only.

## Résumé français

Sur les 500 questions avec Opus 5.6, Basira obtient **496 bonnes réponses** et shmem en publie **492**. Les entrées de Basira sont plus courtes dans 455 cas. Le volume total estimé baisse de **40,37 %**, ou de **40,36 %** avec la même consigne temporelle. Les contextes shmem ont été reconstitués. Leurs tailles en octets concordent avec la publication dans 404 cas. Sur ces seuls cas, l’écart atteint **39,53 %**.

L’étude utilise un classement Basira archivé et une consigne de chronologie révisée. L’écart de quatre réponses ne suffit pas à établir une supériorité générale. Les compteurs de facturation de shmem restent inconnus.
