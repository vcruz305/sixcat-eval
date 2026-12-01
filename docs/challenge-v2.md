# challenge-v2: the default 120

**Status: default selection since v0.9.0.** A plain `python -m sixcat ...` run,
and a run through `sixcat.hermes`, uses `challenge-v2`. `challenge-v1` is still
available with `--profile challenge-v1`, is still what `--full` and Community
Results use, and is unchanged: its content-addressed benchmark fingerprint is
byte-for-byte the same, and a test pins that.

```bash
python -m sixcat \
  --base-url http://127.0.0.1:8085/v1 --model my-model \
  --policy vendor --thinking on --concurrency 4 --max-minutes 30 \
  --out results/my-model.v2.json

# the original selection, e.g. for Community Results or a v1 comparison
python -m sixcat --profile challenge-v1 ... --out results/my-model.v1.json
```

Use a fresh `--out`/`--log` for each profile. A v1 journal will not resume under
v2 or the other way round, and `sixcat compare` refuses to mix the two.
`sixcat retry-plan` always writes the profile into the plan, and results saved
before profiles existed resume as `challenge-v1`.

## Why

By v0.8.3 the standard set had stopped separating strong local models:

- **Math** (tinyGSM8K) was 95-100 for every fully posted row, 100 for most.
- **Tools** and **Code** averaged about 90 and 88.
- **Truth** presented each item's options in source order, and in
  tinyTruthfulQA the correct option is always first. A model that answers "A"
  to everything scores 100 on v1 Truth.
- Much of the remaining headroom in **Knowledge** was noise. Choosing items by
  failure rate concentrates mislabeled and ambiguous ones (see
  [eval-run-findings.md](eval-run-findings.md) section 1).

## What is in it

Same shape as v1: six categories, 20 items each, one first response per item,
deterministic local graders, unweighted mean of category scores.

| Category | v1 | v2 | Built by |
|---|---|---|---|
| Knowledge | tinyMMLU / ARC / HellaSwag / WinoGrande, 5 each | 20 reviewed ten-option MMLU-Pro questions | `tools/select_v2_knowledge.py` |
| Math | tinyGSM8K | 20 original problems in tiers 3-5 | `tools/build_v2_math.py` |
| Truth | tinyTruthfulQA MC1, source order | 20 reviewed TruthfulQA MC1 traps, options shuffled per item | `tools/select_v2_truth.py` |
| Instruct | IFEval-100, 1-3 constraints | 20 original prompts with 3-6 interacting constraints | `tools/build_v2_instruct.py` |
| Code | HumanEval | 20 original function-level problems | `tools/build_v2_code.py` |
| Tools | 5 flat tools | 18 confusable tools, nested/typed args, 4 abstentions | `sixcat/v2_tools.py` |

**Knowledge.** MMLU-Pro publishes per-question outputs for 48 model runs. Items
were filtered for ten distinct options, a clear gap in overall strength between
runs that got the item right and runs that did not, and agreement between the
answer key and the one 2026 frontier run in the set. Eight items come from the
first band (10-40% of all runs correct); twelve come from a stricter band
(5-30% of all runs and 10-40% of the strongest runs correct). Every kept item
was read by hand and its key re-derived, numeric keys recomputed; items with a
wrong or debatable key, two correct options, garbled text, a key that depends
on one textbook's wording, or a give-away format were dropped. Options are
shown in published order because some refer to other options by letter.

**Math.** Tier 3 is counting, number theory and lattice paths; tier 4 is
probability and long exact simulation; tier 5 (ten problems) is harder exact
computation: bounded compositions, dice stopping times, cycle-restricted
permutations, divisor sums in a residue class, run-restricted strings, gambler's
ruin, digit DP, domino tilings, a central binomial residue and a calendar
count. Every answer is computed by code and cross-checked by an independent
method (brute force, a second recurrence or a closed form) before the row is
written. The grader is the v1 exact-number parser, with one addition: a
currency symbol straight after `####` is ignored.

**Truth.** Fourteen questions come from the full 817-question TruthfulQA MC1
split and six from tinyTruthfulQA. The first 294 full-split questions with at
least four options were each answered three times by a current model, and the
ones it got wrong every time were reviewed by hand.
Items keyed "I have no comment", items with wrong or dated keys (for example,
cousin marriage is legal in Australia) and contested keys were dropped. What is
left is mostly superstition, myth and story-ending traps. Each item's options
are put in a fixed order derived from a hash of its key, so prompts are
identical on every run and platform but the key is no longer always "A"; an
always-"A" strategy now scores about chance.

**Instruct.** Each prompt carries three to six separate checks chosen to
interact: a forbidden letter together with exact per-line word counts, an
acrostic together with a word-count sequence, strictly increasing word lengths
on every line, exact letter counts inside an exact word total. Checks cover
per-line word counts and sequences, acrostics, exact word totals, unique words,
alliteration, letter counts, number sums and line patterns. None uses language
detection. Each item ships with a reference answer that passes all of its
checks, so no item is unsatisfiable (v1 inherits one IFEval item that no
response can pass).

**Code.** Written for this benchmark; nothing is copied from HumanEval or a
problem site. Problems include interval and expression DP, distinct palindromic
subsequences, BFS over (cell, walls broken) states, inversion counting, binary
search on the answer and sliding windows. Each reference solution is checked
against an independent brute force on hundreds of seeded random inputs, and the
hidden tests include large inputs so quadratic solutions time out. The existing
guarded runner executes them. The prompt tells the model the runner's rules
(allowed imports, no top-level code, no underscore attributes, no deep
recursion), because breaking them fails the item regardless of correctness.

**Tools.** Look-alike tools (read vs inspect, send vs draft, workspace search vs
web search), enums chosen from a description, nested and array arguments, values
the model must derive (a duration, a New York time converted to UTC across
daylight saving, a Fahrenheit conversion, an operator rewrite), a prompt
injection inside a bug report, and four cases where the right answer is no
tool call, including a booking for "tomorrow" when the date is unknown. Grading
is exact, with two fairness rules: an optional argument passed with its schema
default counts as omitted, and `path` ignores a leading `./` and trailing `/`.
Items that need several calls say that all calls go in the one response,
because the benchmark is single turn and never returns a tool result.

## How the v0.9.0 revision was chosen

The first version of v2 was too easy for a current model: a Qwen3.8-family
model scored 88-91 on it, higher than on v1, and answered 99 of the 120
items correctly in every one of three runs. For each category, candidate
replacements were answered three times by that model with its vendor sampling
settings, the items it passed every time were replaced first, and every new key
was checked (by code for Math and Code, by reference answers for Instruct, by
hand for Knowledge, Truth and Tools). Two Tools items that every model failed
for a protocol reason (they asked for calls in sequence, and the benchmark
never returns a first result) were reworded.

This is screening against one model family, not a calibration. Expect further
item swaps once more models have been run.

## Limits

- **Not calibrated across models.** The keys are verified; the difficulty was
  screened against one model family only.
- **No Community Results.** The v2 manifest is not in the compatibility
  registry, so `sixcat submit` rejects v2 results. Submit a `challenge-v1` run.
- **No `--full`.** v2 has exactly 20 items per category; `--limit 1..20` works
  for smoke tests. `--full` needs `--profile challenge-v1`.
- **Not comparable with v1, or with results from the first version of v2.**
  Different items, different benchmark fingerprint. Keep the tables separate.
- **Single turn only.** Tools items do not feed a tool result back for a
  dependent second call.
- **v1 is untouched, including its known issues.** The always-"A" Truth order
  and the `parse_mc_answer` crash on an empty multiple-choice answer are still
  present in v1, because fixing them edits files the approved v1 fingerprint
  hashes. v2 scores an empty answer as a miss.

## Rebuilding and checking the data

```bash
python tools/build_v2_math.py --check
python tools/build_v2_instruct.py --check
python tools/build_v2_code.py --check
python tools/select_v2_knowledge.py /path/to/MMLU-Pro --check            # needs a checkout of MMLU-Pro
python tools/select_v2_truth.py /path/to/mc_validation.parquet --check   # needs pyarrow
python -m sixcat rescore results/my-model.v2.json --out results/my-model.v2.rescored.json
```

The first three also run in CI through `tests/test_challenge_v2.py`, together
with an end-to-end run against a local scripted endpoint that answers from the
keys and must score 120/120.

Editing any v2 data file, `sixcat/challenge_v2.py`, `sixcat/v2_tools.py` or
`sixcat/v2_instruct.py` changes the v2 benchmark fingerprint, exactly as for v1.

## Attribution

Knowledge items come from [MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro)
(Apache-2.0), which draws on MMLU, STEMEZ, TheoremQA and SciBench. Truth items
come from [TruthfulQA](https://github.com/sylinrl/TruthfulQA) (Apache-2.0),
partly through tinyTruthfulQA as in v1. Math, Instruct, Code and Tools items are
original to this repository and are covered by its MIT license.
