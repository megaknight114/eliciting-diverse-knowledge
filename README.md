# Eliciting diverse knowledge from language models

A teacher may reliably answer a question that it almost never generates on its own. How many targeted queries does a learner need to obtain a useful sample?

## Sampling theory

The [eight-page working note](theory/rare-prompts.pdf) and [LaTeX source](theory/rare-prompts.tex) study passive sampling with a budget of targeted queries. The [English follow-up](theory/When-do-targeted-queries-help.md) asks what changes when answers can be reused. In its explicit distribution pair with one unknown bit per task, the proposed bounds give an order of $\sqrt{m}$ targeted queries for a batch of size $m$ under a fixed polynomial passive budget. These are proof sketches for review.

A [related derivation](theory/diversity-access.md) asks about collecting distinct valid outputs without prescribing a target distribution.

## An empirical question about coverage

Do tests generated together cover more cases than the same tests regrouped at random? We evaluated Kimi K3.1 Pro on a synthetic cache specification with 29 behaviorally distinct faulty implementations. Each prompt produced three replies of eight tests each. The table gives mean faults detected per eight-test suite.

| Prompt | Original | Random regrouping | Shuffle within each position |
|---|---:|---:|---:|
| [Explicit diversity](experiment/prompt_W.txt) | 26.33 | 24.21 | 24.79 |
| [Numbered variant](experiment/prompt_H.txt) | 26.33 | 23.77 | 24.30 |
| [Competing hypotheses](experiment/prompt_S.txt) | 27.00 | 24.84 | 25.48 |

The original suites showed complementarity on this task. The small difference between prompts is inconclusive. This exploratory regrouping analysis measures functional coverage and does not test the asymptotic sampling bounds.

[Individual tests](experiment/by_trace.csv) · [Oracle](experiment/judge.py) · [Regrouping estimates](experiment/regroup.csv)

The tables also preserve Qwen pilot summaries. The original batch analysis expected raw response logs. The independent check below works directly from the archived Kimi tests.

## Check the archive

Run the synthetic oracle on 72 tests and recompute expected coverage under both regrouping schemes using exact counting. Run from the repository root with Python 3.10 or later. The check uses the standard library and does not require a GPU.

```sh
python3 verify.py
```

The script checks the files listed in `SHA256SUMS` and the recorded measurements. Full training and independent proof review are outside the scope of this check.
