<img width="1774" height="887" alt="SixCat benchmark dashboard" src="assets/sixcat-readme-header-v0.2.0.png" />

# sixcat-eval

**120 challenging questions. Six categories. One first-response score. A 30-minute budget.**

[What it is](#what-it-is) · [How it works](#how-it-works) · [Results (challenge-v2)](#results-challenge-v2) · [Historical results](#historical-results) · [Quick start](#quick-start) · [Usage and options](#usage-and-options) · [Documentation](#documentation) · [Contributing](#contributing) · [Attribution and license](#attribution-and-license) · [Release notes](RELEASE_NOTES.md)

## What it is

SixCat is a daily regression check for local models, quantizations and provider-served models, not another benchmark that takes all afternoon.

**Current release: [v0.9.0: challenge-v2 is the default 120](https://github.com/vcruz305/sixcat-eval/releases/tag/v0.9.0).** Evaluate the model behind Hermes using its existing authentication, or let one Hermes model operate a deterministic run against another.

### Where the 120 questions come from

A standard run asks 20 questions in each of six categories. Each category is a fixed, hard slice of a public benchmark or a set written for SixCat, not a random sample. The slices are frozen, so every run of the same release sees the same 120.

**Default selection: `challenge-v2`**

| Category | Derived from | How its 20 were chosen |
|---|---|---|
| Knowledge | [MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro) ten-option questions in law, chemistry, economics, computer science and other subjects | Filtered on MMLU-Pro's published per-question outputs from 48 model runs to keep questions that few runs get right but the strongest do; every answer key was then re-derived by hand |
| Math | Original to SixCat (not GSM8K) | Generated problems in three difficulty tiers, ten of them in the hardest; every answer is computed by code and cross-checked by a second method |
| Truth | [TruthfulQA](https://github.com/sylinrl/TruthfulQA) MC1: 14 questions from the full 817-question split and 6 from tinyTruthfulQA | Screened against a current model, keeping mostly questions it missed three times out of three, then reviewed by hand; answer positions are shuffled per item |
| Instruct | Original to SixCat, in the style of [IFEval](https://github.com/google-research/google-research/tree/master/instruction_following_eval) | Prompts with three to six constraints that interact; each ships with a reference answer proving it can be satisfied |
| Code | Original to SixCat (not HumanEval) | Function-level problems whose hidden tests include large inputs; each reference solution is checked against brute force |
| Tools | Original to SixCat | Single-turn function-calling tasks over 18 look-alike tools; in four of them the right answer is to make no call |

The first draft of this selection was too easy, so it was screened against a Qwen3.8-family model and the items that model passed in every one of three runs were replaced first. That is screening against one model family, not a calibration across many.

**Original selection: `--profile challenge-v1`** (also what `--full` and Community Results use)

| Category | Derived from | The standard 20 |
|---|---|---|
| Knowledge | tinyMMLU, tinyARC, tinyHellaSwag and tinyWinogrande, 100 questions each, from [tinyBenchmarks](https://github.com/felipemaiapolo/tinyBenchmarks) | Five from each set: the ones most often missed in earlier SixCat runs |
| Math | tinyGSM8K (100 problems) | The set's first 20 problems, ordered hardest first from those runs |
| Truth | tinyTruthfulQA MC1 (100 questions) | The set's first 20 questions, ordered hardest first from those runs |
| Instruct | IFEval-100, a 100-prompt subset of Google's [IFEval](https://github.com/google-research/google-research/tree/master/instruction_following_eval) | The 20 prompts with the densest constraints |
| Code | OpenAI [HumanEval](https://github.com/openai/human-eval) (164 tasks) | The 20 tasks with the lowest pass rate across a public [49-model panel](https://ai.rhiza.fr/humaneval/tasks.html) |
| Tools | Original to SixCat | 20 function-calling tasks over five tools |

"Hardest first" is the order inside each `challenge-v1` category. Categories are dispatched round-robin, so a run that hits its time limit, or a smoke test with `--limit N`, has already asked the hardest questions of every category. `--full` runs all 884 questions of the v1 sources in source order.

Scores from the two selections are not comparable. More detail: [challenge-v2](docs/challenge-v2.md), [score contract](docs/scoring.md), [attribution](#attribution-and-license).

## How it works

Standard mode runs 20 items in each category from the default `challenge-v2` selection; `--profile challenge-v1` runs the frozen original selection, with its hardest-first ordering within each category. Categories dispatch round-robin through one bounded concurrent pool so a time-limited run does not finish Knowledge and Math while never reaching Tools.

## Results (challenge-v2)

Default `v0.9.0` `challenge-v2` 120-item scores, sorted by overall, highest first. Every figure matches [Posted results](docs/posted-results.md) and its saved JSON summary under `docs/receipts/challenge-v2/`. These scores are **not comparable** with the historical `challenge-v1` table below.

| date (PT) | model | overall | decode tok/s | precision | hardware / serving | weights (HF) | sixcat | n | post |
|---|---|---:|---|---|---|---|---|---|---|
| 2026-11-30 | k31pro-arm-a6 (BlackFrost-AI API, t=1.0, 64K) ⓛ | 86.67 | 952.2 aggregate (eval concurrency 16, 207K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · vLLM (server-advertised), 1,048,576 ctx, eval concurrency 16 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (104/120) | [receipt](docs/receipts/challenge-v2/k31pro-arm-a6__blackfrost-api__vllm__64k__20261130.json) |
| 2026-11-30 | k31pro-arm-a6 (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 86.67 | 782.9 aggregate (eval concurrency 16, 223K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · vLLM (server-advertised), 1,048,576 ctx, eval concurrency 16 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, default budgets) | 120 (104/120) | [receipt](docs/receipts/challenge-v2/k31pro-arm-a6__blackfrost-api__vllm__default-budget__20261130.json) |
| 2026-12-19 | DeepSeek-V4.1-Flash-1214 (OpenRouter, t=1.0, 64K) ⓝ | 85.83 | 841.4 aggregate (eval concurrency 4, 201K tok) | not pinned (OpenRouter: fp8/fp4/mxfp4/undisclosed; native HF weights FP8/FP4) | hosted · OpenRouter · Hermes raw-model bridge, 1,048,576 ctx, eval concurrency 4 | [deepseek-ai/DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) · upstream | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=1.0, 64K budget) | 120 (103/120) | [receipt](docs/receipts/challenge-v2/deepseek-v4.1-flash-1214__openrouter__64k__20261219.json) |
| 2026-12-26 | Ling-3.3-Flash-1225 (Ant Ling API, t=1.0, 64K) ⓡ | 85.00 | 1,301.6 aggregate (eval concurrency 8, 580K tok) | not disclosed (hosted API; weights not verified) | hosted · Ant Ling API, eval concurrency 8 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=0.95, top_k=20, 64K budget) | 120 (102/120) | [receipt](docs/receipts/challenge-v2/ling-3.3-flash-1225__ant-ling-api__64k__20261226.json) |
| 2026-12-13 | Ling-3.2-Flash (FP8, t=1.0, 64K) ⓚ | 83.33 | 649.4 aggregate (eval concurrency 8, 641K tok) · 147.0 p50 1-stream | FP8 (official weights, no speculative decode) | 8x NVIDIA H200 (141 GB) · SGLang TP=8, 262K ctx, eval concurrency 8 | [inclusionAI/Ling-3.2-flash](https://huggingface.co/inclusionAI/Ling-3.2-flash) · upstream | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (100/120) | [receipt](docs/receipts/challenge-v2/ling-3.2-flash-fp8__8x-h200__sglang__64k__20261213.json) |
| 2026-12-05 | Qwen4-35B-A3B (SAGE-REXL3 3.27bpw, t=1.0) ⓗ | 82.50 | 357.8 (eval 1-stream, 583K tok) | SAGE-REXL3 3.27bpw (15.55 GiB GPU + BF16 PLE host-mmap) + DFlash2 draft | 1x NVIDIA RTX 4090 (24 GB) · DFlash2 speculative decode, 67,584 ctx, 1 slot, eval concurrency 1 | [vcruz305/Qwen4-35B-A3B-SAGE-REXL3-3.27bpw](https://huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-3.27bpw) · [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) · own | v0.9.0 challenge-v2 (vendor qwen3.8, thinking on, t=1.0, 64K budget) | 120 (99/120) | [recipe](https://github.com/vcruz305/Qwen4-35B-A3B-SAGE-EXL3-recipe) · [receipt](docs/receipts/challenge-v2/qwen4-35b-a3b-sage-rexl3-3.27bpw__rtx4090__20261205.json) |
| 2026-12-19 | METAMUSIL-1.5 (SAGE-REXL3 4.38bpw, t=1.0, 64K) ⓞ | 80.83 | 157.6 (eval 1-stream, 521K tok) | SAGE-REXL3 4.38bpw (16.28 GiB GPU) + DFlash2 4.00bpw draft (1.62 GiB) | 1x NVIDIA RTX 4090 (24 GB) · DFlash2 speculative decode, Q4 KV, 262K ctx, 1 slot, eval concurrency 1 | [vcruz305/METAMUSIL-1.5-SAGE-REXL3-4.38bpw](https://huggingface.co/vcruz305/METAMUSIL-1.5-SAGE-REXL3-4.38bpw) · [vcruz305/Muse-Glimmer-1.5-30B-DFlash2-SAGE-REXL3-4.00bpw](https://huggingface.co/vcruz305/Muse-Glimmer-1.5-30B-DFlash2-SAGE-REXL3-4.00bpw) · own | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=0.95, top_k=64, 64K budget) | 120 (97/120) | [receipt](docs/receipts/challenge-v2/metamusil-1.5-sage-rexl3-4.38bpw__rtx4090__64k__20261219.json) |
| 2026-12-19 | DeepSeek-V4.1-Flash-1214 (SAGE-REXL3 1.55bpw, t=1.0, 64K) ⓟ | 80.00 | 51.2 aggregate (eval concurrency 4, 346K tok) · 27.4 p50 1-stream knee | SAGE-REXL3 1.55bpw (109.4 GiB GPU + 189.1 GiB host-mmap Engram) + native MTP | 1x DGX Spark · native MTP speculative decode, Q4 KV, prefix cache on, 262K ctx, 4 slots, eval concurrency 4 | [vcruz305/DSV4.1-Flash-1214-SAGE-REXL3-1.55bpw](https://huggingface.co/vcruz305/DSV4.1-Flash-1214-SAGE-REXL3-1.55bpw) · own | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=1.0, 64K budget) | 120 (96/120) | [receipt](docs/receipts/challenge-v2/dsv41-flash-1214-sage-rexl3-1.55bpw__dgx-spark__20261219.json) |
| 2026-12-05 | Qwen4-35B-A3B (SAGE-REXL3 4.65bpw, t=1.0) ⓗ | 79.17 | 167.4 aggregate (eval concurrency 8, 577K tok) | SAGE-REXL3 4.65bpw (21.81 GiB GPU + BF16 PLE host-mmap) + DFlash2 draft | 1x DGX Spark · DFlash2 speculative decode, 262K ctx, 8 slots, eval concurrency 8 (retry at 4) | [vcruz305/Qwen4-35B-A3B-SAGE-REXL3-4.65bpw](https://huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-4.65bpw) · [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) · own | v0.9.0 challenge-v2 (vendor qwen3.8, thinking on, t=1.0, 64K budget) | 120 (95/120) | [recipe](https://github.com/vcruz305/Qwen4-35B-A3B-SAGE-EXL3-recipe) · [receipt](docs/receipts/challenge-v2/qwen4-35b-a3b-sage-rexl3-4.65bpw__dgx-spark__20261205.json) |
| 2026-12-06 | Qwen4-35B-A3B (BF16, t=1.0, 64K) ⓘ | 78.33 | 94.2 aggregate (eval concurrency 16, 601K tok) | BF16 (official weights, no speculative decode) | 1x DGX Spark · vLLM, 262K ctx, 16 slots, eval concurrency 16 (retry at 1) | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (94/120) | [receipt](docs/receipts/challenge-v2/qwen4-35b-a3b-bf16__dgx-spark__vllm__64k__20261206.json) |
| 2026-12-13 | Ling-3.2-Flash (SAGE-REXL3 1.57bpw, t=1.0, 64K) ⓚ | 78.33 | 129.0 / 144.5 aggregate (eval concurrency 8 / retry 4, 974K tok) · 97.0 p50 1-stream | SAGE-REXL3 1.57bpw (106.25 GiB GPU) + native MTP | 1x NVIDIA B200 (180 GB) · native MTP speculative decode, prefix cache on, 262K ctx, 8 slots, eval concurrency 8 (retry at 4) | [vcruz305/Ling-3.2-Flash-SAGE-REXL3-1.57bpw](https://huggingface.co/vcruz305/Ling-3.2-Flash-SAGE-REXL3-1.57bpw) · own | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (94/120) | [receipt](docs/receipts/challenge-v2/ling-3.2-flash-sage-rexl3-1.57bpw__b200__64k__20261213.json) |
| 2026-12-19 | Muse-Glimmer-1.5 (OpenRouter, t=1.0, 64K) ⓝ | 75.83 | 993.9 aggregate (eval concurrency 4, 137K tok) | not pinned (OpenRouter: DeepInfra fp4 or Inworld undisclosed; native HF weights BF16) | hosted · OpenRouter · Hermes raw-model bridge, 1,048,576 ctx, eval concurrency 4 | [meta-models/Muse-Glimmer-1.5-30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) · upstream | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=0.95, top_k=64, 64K budget) | 120 (91/120) | [receipt](docs/receipts/challenge-v2/muse-glimmer-1.5__openrouter__64k__20261219.json) |
| 2026-12-13 | Cyber-Frost-Flash (BlackFrost-AI API, t=1.0, 64K) ⓛ | 74.17 | 1,882.5 aggregate (eval concurrency 16, 465K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · vLLM (server-advertised), 262,144 ctx, eval concurrency 16 | — | v0.9.0 challenge-v2 (vendor qwen3.8, thinking on, t=1.0, 64K budget) | 120 (89/120) | [receipt](docs/receipts/challenge-v2/cyber-frost-flash__blackfrost-api__vllm__64k__20261213.json) |
| 2026-11-30 | zero-cool-mini (BlackFrost-AI API, t=1.0, 64K) ⓛ | 74.17 | 2,513.6 aggregate (eval concurrency 64, 350K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · SGLang (server-advertised), 262,144 ctx, eval concurrency 64 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (89/120) | [receipt](docs/receipts/challenge-v2/zero-cool-mini__blackfrost-api__sglang__64k__20261130.json) |
| 2026-12-03 | MiniCPM5-15B-A2.5B (OpenBMB API, pre-release, t=1.0) ⓜ | 73.33 | 616.4 aggregate in segment 1 (eval concurrency 16; 483K tok over 3 segments) | not disclosed (vendor-hosted, pre-release) | hosted · OpenBMB / ModelBest pre-release API · vendor-hosted, eval concurrency 16 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, top_p=0.95, default budgets) | 120 (88/120) | [receipt](docs/receipts/challenge-v2/minicpm5-15b-a2.5b__openbmb-api__default-budget__20261203.json) |
| 2026-12-05 | Qwen4-35B-A3B (BF16, t=1.0, default budgets) ⓘ | 72.50 | 66.9 aggregate (eval concurrency 8, 418K tok) | BF16 (official weights, no speculative decode) | 1x DGX Spark · vLLM, 262K ctx, 16 slots, eval concurrency 8 (retry at 3) | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, default budgets) | 120 (87/120) | [receipt](docs/receipts/challenge-v2/qwen4-35b-a3b-bf16__dgx-spark__vllm__default-budget__20261205.json) |
| 2026-12-13 | DeepSeek-V4.1-Flash-1017 (SAGE-REXL3 1.55bpw, t=1.0, 64K) ⓙ | 71.67 | 109.9 aggregate (eval concurrency 4, 715K tok) · 79.4 p50 1-stream | SAGE-REXL3 1.55bpw (108.5 GiB GPU + 189.1 GiB host-mmap Engram) + native MTP | 2x NVIDIA RTX PRO 6000 Blackwell (96 GB) · TP=2, native MTP speculative decode, Q4 KV, prefix cache on, 262K ctx, 4 slots, eval concurrency 4 | [vcruz305/DSV4.1-Flash-1017-SAGE-REXL3-1.55bpw](https://huggingface.co/vcruz305/DSV4.1-Flash-1017-SAGE-REXL3-1.55bpw) · own | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, 64K budget) | 120 (86/120) | [receipt](docs/receipts/challenge-v2/dsv41-flash-1017-sage-rexl3-1.55bpw__2x-rtx-pro-6000__20261213.json) |
| 2026-11-30 | cyber-frost-v2 (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 71.67 | 848.5 aggregate (eval concurrency 16, 364K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · vLLM (server-advertised), 262,144 ctx, eval concurrency 16 | — | v0.9.0 challenge-v2 (vendor qwen3.8, thinking on, t=1.0, default budgets) | 120 (86/120) | [receipt](docs/receipts/challenge-v2/cyber-frost-v2__blackfrost-api__vllm__default-budget__20261130.json) |
| 2026-11-30 | orca-inkling-ablit (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 68.33 | 1,639.0 aggregate (eval concurrency 16, 428K tok) | not disclosed (hosted API; weights not verified) | hosted · BlackFrost-AI public API · SGLang (server-advertised), 262,144 ctx, eval concurrency 16 | — | v0.9.0 challenge-v2 (custom, thinking on, t=1.0, default budgets) | 120 (82/120) | [receipt](docs/receipts/challenge-v2/orca-inkling-ablit__blackfrost-api__sglang__default-budget__20261130.json) |

Categories, same order:

| model | knowledge | math | truth | instruct | code | tools |
|---|---:|---:|---:|---:|---:|---:|
| k31pro-arm-a6 (BlackFrost-AI API, t=1.0, 64K) ⓛ | 90 | 100 | 60 | 90 | 100 | 80 |
| k31pro-arm-a6 (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 95 | 95 | 55 | 90 | 90 | 95 |
| DeepSeek-V4.1-Flash-1214 (OpenRouter, t=1.0, 64K) ⓝ | 90 | 100 | 55 | 100 | 100 | 70 |
| Ling-3.3-Flash-1225 (Ant Ling API, t=1.0, 64K) ⓡ | 75 | 100 | 55 | 95 | 100 | 85 |
| Ling-3.2-Flash (FP8, t=1.0, 64K) ⓚ | 70 | 95 | 60 | 100 | 95 | 80 |
| Qwen4-35B-A3B (SAGE-REXL3 3.27bpw, t=1.0) ⓗ | 85 | 95 | 70 | 80 | 80 | 85 |
| METAMUSIL-1.5 (SAGE-REXL3 4.38bpw, t=1.0, 64K) ⓞ | 60 | 95 | 50 | 100 | 95 | 85 |
| DeepSeek-V4.1-Flash-1214 (SAGE-REXL3 1.55bpw, t=1.0, 64K) ⓟ | 65 | 90 | 45 | 95 | 100 | 85 |
| Qwen4-35B-A3B (SAGE-REXL3 4.65bpw, t=1.0) ⓗ | 75 | 95 | 65 | 80 | 75 | 85 |
| Qwen4-35B-A3B (BF16, t=1.0, 64K) ⓘ | 80 | 95 | 65 | 70 | 75 | 85 |
| Ling-3.2-Flash (SAGE-REXL3 1.57bpw, t=1.0, 64K) ⓚ | 70 | 75 | 60 | 95 | 100 | 70 |
| Muse-Glimmer-1.5 (OpenRouter, t=1.0, 64K) ⓝ | 65 | 85 | 55 | 75 | 95 | 80 |
| Cyber-Frost-Flash (BlackFrost-AI API, t=1.0, 64K) ⓛ | 80 | 90 | 25 | 70 | 90 | 90 |
| zero-cool-mini (BlackFrost-AI API, t=1.0, 64K) ⓛ | 75 | 90 | 25 | 85 | 90 | 80 |
| MiniCPM5-15B-A2.5B (OpenBMB API, pre-release, t=1.0) ⓜ | 75 | 85 | 45 | 75 | 85 | 75 |
| Qwen4-35B-A3B (BF16, t=1.0, default budgets) ⓘ | 65 | 80 | 70 | 70 | 65 | 85 |
| DeepSeek-V4.1-Flash-1017 (SAGE-REXL3 1.55bpw, t=1.0, 64K) ⓙ | 55 | 100 | 20 | 85 | 90 | 80 |
| cyber-frost-v2 (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 80 | 80 | 30 | 75 | 85 | 80 |
| orca-inkling-ablit (BlackFrost-AI API, t=1.0, default budgets) ⓛ | 60 | 85 | 45 | 95 | 70 | 55 |

- **ⓗ** Qwen4-35B-A3B SAGE-REXL3 `3.27bpw` (RTX 4090) and `4.65bpw` (DGX Spark) with upstream [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) draft, from the owner's Sixcat `v0.9.0` `challenge-v2` receipts (2026-12-05 PT; `--policy vendor --policy-family qwen3.8 --thinking on --seed 1 --max-minutes 0`, `t=1.0`, `top_p=0.95`, `top_k=20`, `65,536`-token budget on all 6 categories, local Code executed). All `120/120` items scored with `0` errors. `3.27bpw` completed in 27.1 min (`583,073` tok, `357.8 tok/s` session throughput; `2` truncations in thinking at `65,536` [1 math, 1 code], `4` loop failures [1 math, 3 code]). `4.65bpw` completed in 2 segments across 57.4 min (`576,824` tok, `167.4 tok/s` aggregate: 111 items at concurrency 8 plus 9 queue-timeout items via `--retry remaining` at concurrency 4; `2` code truncations in thinking at `65,536`, `5` loop failures [1 knowledge, 1 math, 3 code]). Paired across all 120 items: 88 both pass, 14 both fail, 11 `3.27`-only wins, 7 `4.65`-only wins (exact two-sided McNemar `p = 0.4807`, within single-seed `t=1.0` sampling variance).

- **ⓘ** Qwen4-35B-A3B official BF16 weights ([Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) @ `c06f0c1`), from the owner's Sixcat `v0.9.0` `challenge-v2` receipts on 1x DGX Spark (vLLM `vllm/vllm-openai:qwen4-arm64-cu132`, no speculative decode, 262,144 ctx, text-only `--language-model-only`, `--tokenizer-mode hf` with the repo's official `tokenizer-compat` chat template so no repo Python ran, reasoning/tool parser `qwen4`). No reviewed Sixcat family exists for Qwen4, so both runs use `--policy custom` with the model card's thinking values (`t=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0`, `seed=1`, thinking on), numerically the same sampling as the ⓗ rows. **64K** (2026-12-06 PT): `65,536`-token budget on all 6 categories, concurrency 16, `--max-minutes 0`, `--request-timeout 21600`; 94/120 in 112 min (`600,646` tok, `94.2 tok/s` aggregate in the main segment; 3 think truncations at `65,536` [1 math, 2 code], 5 loop failures [1 knowledge, 1 math, 1 instruct, 2 code]); 1 code item interrupted when the Spark host-memory watchdog stopped the server was completed via `--retry remaining` at 1 stream. Directly comparable with ⓗ: paired against `4.65bpw`, 3 BF16-only vs 4 `4.65`-only wins (McNemar `p = 1.0`); against `3.27bpw`, 8 vs 13 (`p = 0.38`), within single-seed `t=1.0` variance. **Default budgets** (2026-12-05 PT): Sixcat's default per-category budgets, concurrency 8; 87/120 (`418,370` tok, `66.9 tok/s` aggregate in the main segment; 10 think truncations at the default budget [2 knowledge, 4 math, 4 code], 7 loop failures [2 knowledge, 1 math, 4 code]); 3 code items that hit the 1,800 s per-request timeout were completed via `--retry remaining` at 3 streams. Not comparable with the 64K rows: 7 of its 10 truncated items pass at 64K.

- **ⓙ** DeepSeek-V4.1-Flash-1017 SAGE-REXL3 `1.55bpw` ([vcruz305/DSV4.1-Flash-1017-SAGE-REXL3-1.55bpw](https://huggingface.co/vcruz305/DSV4.1-Flash-1017-SAGE-REXL3-1.55bpw) @ `c40cf25`, `108.5 GiB` GPU weights + `189.1 GiB` host-mmap Engram, native MTP speculative decode), from the owner's Sixcat `v0.9.0` `challenge-v2` receipt on 2x NVIDIA RTX PRO 6000 Blackwell (96 GB, `TP=2`, Q4 KV, prefix cache on, `262,144` ctx, 4 slots, 2026-12-13/14 PT; `--policy custom --thinking on --seed 1 --max-minutes 0`, `t=1.0`, `top_p=0.95`, `65,536`-token budget on all 6 categories, local Code executed). All `120/120` items completed in a single segment across `108.4 min` with `0` errors (`714,813` tok, `109.9 tok/s` aggregate; `4` truncations in thinking at `65,536` [3 instruct, 1 code], `8` loop failures [2 knowledge, 1 truth, 3 instruct, 2 code]; MTP `65.4%` accepted [`487,996 / 745,996`], `18` prefix cache hits saving `34,182` prompt tokens). Sixcat speed suite (`t=1.0`, MTP + prefix cache on): `79.4 tok/s` p50 at 1 stream (`84.0` max), `50.4` p50 (`94.3` agg) at 2 streams, `29.4` p50 (`111.5` agg) at 4 streams. All `16` truth misses finished cleanly (`finish = stop`, mean `885` tok, `0` truncations, `1` loop).

- **ⓚ** Ling-3.2-Flash official FP8 weights ([inclusionAI/Ling-3.2-flash](https://huggingface.co/inclusionAI/Ling-3.2-flash) @ `e3042e5`) and SAGE-REXL3 `1.57bpw` ([vcruz305/Ling-3.2-Flash-SAGE-REXL3-1.57bpw](https://huggingface.co/vcruz305/Ling-3.2-Flash-SAGE-REXL3-1.57bpw) @ `60b02e9`, `106.25 GiB` GPU, native MTP speculative decode), from the owner's matched Sixcat `v0.9.0` `challenge-v2` receipts (2026-12-13 PT; identical `policy_fingerprint = 44c1da4890a4`, `--policy custom --thinking on --seed 1 --max-minutes 0`, `t=1.0`, `top_p=0.95`, `top_k=20`, `65,536`-token budget on all 6 categories, local Code executed). **FP8** (8x NVIDIA H200 141 GB, SGLang `lmsysorg/sglang:ling-3.2-flash`, `TP=8`, no speculative decode, `262,144` ctx, concurrency 8): all `120/120` items in a single `16.4 min` segment with `0` errors (`100/120` = `83.33%`; `640,780` tok, `649.4 tok/s` aggregate; `3` truncations at `65,536` [2 knowledge, 1 math], `5` loop failures [4 knowledge, 1 math]; speed suite `147.0 tok/s` p50 at 1 stream, `96.8` p50/stream at 8 streams). **SAGE-REXL3 `1.57bpw`** (1x NVIDIA B200 180 GB, native MTP speculative decode, prefix cache on, `262,144` ctx, 8 slots): all `120/120` items scored with `0` final errors (`94/120` = `78.33%`; `974,272` tok; `83` items in the initial concurrency-8 pass plus `29` at concurrency 8 [`129.0 tok/s` agg] and `8` at concurrency 4 [`144.5 tok/s` agg] via `--retry remaining`; `4` think truncations at `65,536` [1 knowledge, 2 math, 1 instruct], `9` loop failures [4 knowledge, 4 math, 1 instruct]; speed suite `97.0 tok/s` p50 [`122.1` max] at 1 stream, `43.6` p50 at 4 streams, `26.6` p50 at 8 streams). Paired across all 120 items against FP8: 91 both pass, 17 both fail, 9 FP8-only wins, 3 `1.57bpw`-only wins (exact two-sided McNemar `p = 0.1460`, within single-seed `t=1.0` variance).

- **ⓛ** BlackFrost-AI hosted models (`k31pro-arm-a6`, `Cyber-Frost-Flash`, `zero-cool-mini`, `cyber-frost-v2`, `orca-inkling-ablit`), run by the owner against BlackFrost-AI's public API endpoints with Sixcat `v0.9.0` `challenge-v2` (2026-11-30 PT; Cyber-Frost-Flash 2026-12-13 PT; thinking on, `--max-minutes 0`, local Code executed in the host-guarded worker). Model names are the server-advertised ids. Weights, precision and quantization are not disclosed and were not verified, so each row measures the endpoint as served on that date. `Cyber-Frost-Flash` and `cyber-frost-v2` use the vendor qwen3.8 sampling adopted for these names (`t=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0`; not a reviewed Sixcat family for them); the others use `--policy custom` with `t=1.0` only (server defaults for the rest). No seed was set. Every run scored `120/120` items with `0` errors in one segment. k31pro-arm-a6 64K: `0` truncations, `0` loop failures, 217 s; a later 16-item `--retry failed` segment is recorded in the receipt, but the per-item rows and overall are the first responses (`86.67`). k31pro-arm-a6 default budgets: `3` truncations in thinking (1 math, 2 code), `1` loop failure (math), 284 s. Cyber-Frost-Flash 64K: `2` truncations in thinking at `65,536` (1 instruct, 1 code), `5` loop failures (2 knowledge, 2 truth, 1 instruct), 247 s. zero-cool-mini 64K at concurrency 64: `1` truncation in thinking at `65,536` (math), `3` loop failures (1 math, 2 truth), 139 s. cyber-frost-v2 default budgets: `4` truncations in thinking (2 math, 2 code), `5` loop failures (3 truth, 2 instruct), 429 s. orca-inkling-ablit default budgets: `5` truncations in thinking (1 knowledge, 3 math, 1 code), `3` loop failures (2 knowledge, 1 math), 261 s. 64K rows and default-budget rows are not comparable with each other. Decode figures are aggregate eval throughput against a shared remote endpoint, not the Sixcat speed suite.

- **ⓜ** MiniCPM5-15B-A2.5B on OpenBMB's pre-release hosted API (2026-12-03 PT), Sixcat `v0.9.0` `challenge-v2`, `--policy custom` (`t=1.0`, `top_p=0.95`), thinking on, default budgets, eval concurrency 16, local Code executed. 113 items were scored in the first segment (7 transport errors), 1 in a second segment (6 errors), and the last 6 via `--retry remaining`; the receipt has `120/120` scored and `0` errors. `6` truncations in thinking (2 knowledge, 3 math, 1 code), `9` loop failures (2 knowledge, 1 math, 2 truth, 1 instruct, 3 code). Precision and the serving stack behind the API are not disclosed. Different selection and sampling from the ⓖ `challenge-v1` row (strict, `t=0`), so the two are not comparable.
- **ⓝ** `deepseek/deepseek-v4.1-flash-1214` and `meta/muse-glimmer-1.5` on OpenRouter (2026-12-19 PT), run through the Hermes raw-model bridge with Sixcat `v0.9.0` `challenge-v2` (`--policy custom --thinking on --seed 1 --max-minutes 0`, `65,536`-token budget on all 6 categories, eval concurrency 4, local host-guarded Code executed). Sampling follows each model's official Hugging Face card: DeepSeek `t=1.0`, `top_p=1.0` (`policy_fingerprint = c1486cec274a`, [deepseek-ai/DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214)); Muse Glimmer 1.5 `t=1.0`, `top_p=0.95`, `top_k=64` (`policy_fingerprint = 23c5fbc8038f`, [meta-models/Muse-Glimmer-1.5-30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B)). Both scored `120/120` items in a single segment with `0` errors and `0` truncations. DeepSeek-V4.1-Flash-1214: `103/120` (`85.83%`), `201,384` tok in `239.3 s` (`841.4 tok/s` aggregate, `3` loop failures [1 knowledge, 2 truth]). Muse-Glimmer-1.5: `91/120` (`75.83%`), `137,004` tok in `137.8 s` (`993.9 tok/s` aggregate, `3` loop failures [1 math, 2 truth]). Upstream provider and serving quantization are not pinned or logged per request by the bridge, so weights are not verified at runtime: on 2026-12-19 OpenRouter's `/endpoints` catalog listed 62 endpoints across 43 providers for `deepseek/deepseek-v4.1-flash-1214` (`21` fp8, `8` fp4, `3` mxfp4, `30` undisclosed; native HF weights are hybrid FP8/FP4) and only 2 endpoints for `meta/muse-glimmer-1.5` (DeepInfra `fp4` and Inworld undisclosed; native HF weights are BF16). Decode figures are aggregate eval throughput against OpenRouter, not the Sixcat speed suite.

- **ⓞ** METAMUSIL-1.5 SAGE-REXL3 `4.38bpw` ([vcruz305/METAMUSIL-1.5-SAGE-REXL3-4.38bpw](https://huggingface.co/vcruz305/METAMUSIL-1.5-SAGE-REXL3-4.38bpw) @ `930005f`, `16.28 GiB` GPU weights) with [vcruz305/Muse-Glimmer-1.5-30B-DFlash2-SAGE-REXL3-4.00bpw](https://huggingface.co/vcruz305/Muse-Glimmer-1.5-30B-DFlash2-SAGE-REXL3-4.00bpw) (@ `dece196`, `1.62 GiB` DFlash2 draft), from the owner's Sixcat `v0.9.0` `challenge-v2` receipt on 1x NVIDIA RTX 4090 (24 GB, DFlash2 speculative decode, Q4 KV, `262,144` ctx, 1 slot, eval concurrency 1, 2026-12-19 PT; `--policy custom --thinking on --seed 1 --max-minutes 0`, `t=1.0`, `top_p=0.95`, `top_k=64`, `65,536`-token budget on all 6 categories, `policy_fingerprint = 23c5fbc8038f`, local host-guarded Code executed). All `120/120` items completed in a single `55.1 min` segment with `0` errors (`97/120` = `80.83%`; `520,930` tok [`506,746` reasoning + `14,184` answer], `157.6 tok/s` single-stream eval throughput; `1` truncation in thinking at `65,536` [math], `9` loop failures [4 knowledge, 1 math, 3 truth, 1 code]). Paired across all 120 items against the ⓝ OpenRouter `meta/muse-glimmer-1.5` 64K run (same `policy_fingerprint = 23c5fbc8038f` and `benchmark_fingerprint`): 85 both pass, 17 both fail, 12 METAMUSIL-only wins, 6 OpenRouter-only wins (exact two-sided McNemar `p = 0.2379`; note that this local run served the model's native template default reasoning strength `xhigh` / `512` [`521K` tok] vs `137K` tok on OpenRouter). Decode figure is single-stream eval throughput, not the Sixcat speed suite.

- **ⓟ** DeepSeek-V4.1-Flash-1214 SAGE-REXL3 `1.55bpw` ([vcruz305/DSV4.1-Flash-1214-SAGE-REXL3-1.55bpw](https://huggingface.co/vcruz305/DSV4.1-Flash-1214-SAGE-REXL3-1.55bpw) @ `943a30c`, `109.4 GiB` GPU weights + `189.1 GiB` host-mmap Engram, native MTP speculative decode), from the owner's Sixcat `v0.9.0` `challenge-v2` receipt on 1x DGX Spark (native MTP speculative decode, Q4 KV, prefix cache on, `262,144` ctx, 4 slots, eval concurrency 4, Vision ON, 2026-12-19 PT; `--policy custom --thinking on --seed 1`, `t=1.0`, `top_p=1.0`, `65,536`-token budget on all 6 categories, `policy_fingerprint = c1486cec274a`, `benchmark_fingerprint = 384aca4c5809adefa5998ccfd0dc144966271554e0a6fdebf8ac94943f884347`, local host-guarded Code executed). All `120/120` items completed in a single `112.7 min` segment with `0` errors (`96/120` = `80.00%`; `346,294` tok, `51.2 tok/s` aggregate; `0` truncations; `4` loop failures [2 knowledge, 1 math, 1 truth]; native MTP `58.4%` accepted [`211,474 / 362,365`]). Sampling policy is identical to the ⓝ OpenRouter `deepseek/deepseek-v4.1-flash-1214` 64K run (`policy_fingerprint = c1486cec274a`, `103/120`); paired across all 120 items: 91 both pass, 12 both fail, 5 local-only wins, 12 OpenRouter-only wins. Throughput knee at `t=1.0`, thinking on: `27.4 tok/s` p50 at 1 stream, `37.0` aggregate at 2 streams, `50.4` aggregate at 4 streams (eval ran at concurrency 4; the decode figure is aggregate eval throughput, not the Sixcat speed suite).

- **ⓡ** `Ling-3.3-flash-1225` on the hosted Ant Ling API (2026-12-26 PT), from the owner's Sixcat `v0.9.0` `challenge-v2` receipt (`--policy custom --thinking on --seed 1 --max-minutes 0`, `t=1.0`, `top_p=0.95`, `top_k=20`, `65,536`-token budget on all 6 categories, eval concurrency 8, `policy_fingerprint = 44c1da4890a4`, the same as the ⓚ Ling-3.2-Flash rows; local host-guarded Code executed). All `120/120` items scored in a single `7.4 min` segment with `0` errors and `0` truncations (`102/120` = `85.00%`; `579,554` tok, `1,301.6 tok/s` aggregate; `4` loop failures [3 knowledge, 1 truth]). **This row is the first of four runs with identical settings and is the highest of them:** `85.00`, `83.33`, `81.67`, `80.83` (mean `82.71`); the fixed seed did not make the runs repeatable. Weights, precision and serving stack are not disclosed and were not verified. The API accepts this model name but does not include it in its model list. The decode figure is aggregate eval throughput on a shared remote endpoint, not the Sixcat speed suite.

## Historical results

[The original 0.5.1 README](README-v0.5.1.md), including its model results and self-evaluation caveats, is preserved unchanged. Do not compare those scores directly with parser-v5 results. [Release notes](RELEASE_NOTES.md) describe the migration.

Public scores posted by [Victor (@ViC305)](https://x.com/ViC305) are transcribed in [Posted results](docs/posted-results.md). The v0.5.1 receipts stay on that archived page. The posted GLM-5.3 88.3 slice is a different run from the archived 91.7 receipt, and the posted Qwen3.8-27B board rows are different setups from the archived EXL3 4.00bpw 75.0 receipt.

Sorted by overall, highest first. Every figure is copied from [Posted results](docs/posted-results.md). These are `challenge-v1` (or earlier) scores; they are not comparable with default `challenge-v2` runs.

| date (PT) | model | overall | decode tok/s | precision | hardware / serving | weights (HF) | sixcat | n | post |
|---|---|---:|---|---|---|---|---|---|---|
| 2026-11-21 | MiniCPM5-15B-A2.5B (OpenBMB API, pre-release) ⓖ | 90.83 | ~162 (1-stream end-to-end API probe, not the speed suite) | not disclosed (vendor-hosted) | hosted · OpenBMB / ModelBest API (`api.modelbest.cn`), pre-release access; Hermes raw-model bridge, eval concurrency 4 | — (weights not yet released) | v0.8.3 (strict, thinking on, t=0) | 120 (109/120) | — |
| 2026-10-17 | Qwen3.8-Flash-Next (FP4-Local, TP1) ⓐ | 90.8 | 68 | FP4-Local | 1x DGX Spark · b12x vLLM + MTP4 | [nvidia/Qwen3.8-Flash-Next-FP4-Local](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-FP4-Local) · upstream, linked in article | — (vendor policy, thinking on) | 120 (109/120) | [post](https://x.com/ViC305/status/2111523015234384166) |
| 2026-08-22 | Ox Alpha (via Nous Portal) † | 90.0 (partial) † | n/p | cloud | hosted · Nous Portal API | — | — | 60-item slice (54/60) | [post](https://x.com/ViC305/status/2091361652776292473) |
| 2026-10-17 | Qwen3.8-Flash-Next NVFP4 (NVIDIA) | 89.9 | 18.70 | NVFP4 | 1x DGX Spark · b12x vLLM, base decode | [nvidia/Qwen3.8-Flash-Next-NVFP4](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4) · upstream, linked in article | — (vendor policy, thinking on) | 119 | [post](https://x.com/ViC305/status/2111523015234384166) |
| 2026-10-17 | Qwen3.8-Flash-Next FP4-Local TP2 † | 89.72 (partial) † | 46.35 | FP4-Local | 2x DGX Spark · distributed b12x vLLM | [nvidia/Qwen3.8-Flash-Next-FP4-Local](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-FP4-Local) · upstream, linked in article | — (vendor policy, thinking on) | 118/120 eligible | [post](https://x.com/ViC305/status/2111523015234384166) |
| 2026-09-09 | Qwen3.8-Flash-Next (GGUF Q4_K_M, BF16 PLE on NVMe, MTP on) ‖ | 89.2 | 32.9 (p50) | GGUF Q4_K_M (BF16 PLE on NVMe, MTP on) | 1x DGX Spark · llama.cpp | [vcruz305/Qwen3.8-Flash-Next-GGUF](https://huggingface.co/vcruz305/Qwen3.8-Flash-Next-GGUF) · own, matched by name | v0.5.1 (vendor, thinking on) | 120 | [post](https://x.com/ViC305/status/2097723351993385463) |
| 2026-11-07 | Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=1.0) ⓕ | 89.17 | — | SAGE-REXL3 4.50bpw (16.08 GiB) + DFlash2 4.55bpw draft (1.26 GB) | 1x DGX Spark · rexl3-serve 0.1.1-dev, DFlash2 draft (`--spec auto`), 262K ctx, 8 slots, eval concurrency 8 | [vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) · [vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3) · own | v0.8.3 (vendor qwen3.8, thinking on, t=1.0) | 120 (107/120) | [card](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) |
| 2026-11-06 | Ripple-65B-Preview (SAGE-REXL3 5.41bpw) ⓔ | 88.89 | 64.8 (greedy) / 53.1 (t=0.6) | SAGE-REXL3 5.41bpw (~42.1 GiB) + DFlash2 4.55bpw EXL3 draft (2.19 GB) | 1x NVIDIA RTX PRO 6000 Blackwell (96 GB) · SGLang 0.5.19 + sglang-exl3, DFlash2 (16 draft tok), 131K ctx | [vcruz305/Ripple-65B-Preview-SAGE-REXL3-5.41bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-5.41bpw) · [vcruz305/Ripple-65B-Preview-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Ripple-65B-Preview-DFlash2-SAGE-REXL3) · own | v0.8.3 (custom, thinking on, t=0.6) | 120 (118/120) | [recipe](https://github.com/vcruz305/Ripple-65B-Preview-EXL3-SGLang-recipe) |
| 2026-08-22 | GLM-5.3 (via ZenMux) † ‡ | 88.3 (partial) † ‡ | n/p | cloud | hosted · ZenMux API | [zai-org/GLM-5.3](https://huggingface.co/zai-org/GLM-5.3) · upstream, variant not stated | — | 60-item slice (53/60) | [post](https://x.com/ViC305/status/2091361652776292473) |
| 2026-09-09 | Qwen3.8-Flash-Next (EXL3 3.05bpw) ‖ ◊ | 86.7 | 47.6 (p50) | EXL3 3.05bpw (turboderp 3.05bpw_h5_ng5 per his recipe) | 1x DGX Spark · vLLM + vllm-exl3 | [turboderp/Qwen3.8-Flash-Next-exl3@3.05bpw_h5_ng5](https://huggingface.co/turboderp/Qwen3.8-Flash-Next-exl3/tree/3.05bpw_h5_ng5) · upstream, least certain ◊ | v0.5.1 (vendor, thinking on) | 120 | [post](https://x.com/ViC305/status/2097723351993385463) |
| 2026-10-26 | Nanbeige4.3-33B (dense, Llama-arch) ⓓ | 86.67 | 33.82 (token-weighted, 107 requests) | SAGE-EXL3 4.50bpw (4.499880554 decoder-body bpw, 8-bit embeddings/head), 18.35 GiB | 1x NVIDIA RTX 4090 (24 GB) · ExLlamaV3 + TabbyAPI, 36,864 ctx, Q4 KV, batch 1 | [vcruz305/Nanbeige4.3-33B-SAGE-EXL3-4.50bpw](https://huggingface.co/vcruz305/Nanbeige4.3-33B-SAGE-EXL3-4.50bpw) · own | v0.8.3 (strict, thinking ON) | 120 (104/120) | [post](https://x.com/ViC305/status/2114763560345805041) |
| 2026-11-07 | Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=0.6) ⓕ | 86.67 | — | SAGE-REXL3 4.50bpw (16.08 GiB) + DFlash2 4.55bpw draft (1.26 GB) | 1x DGX Spark · rexl3-serve 0.1.1-dev, DFlash2 draft (`--spec auto`), 262K ctx, 8 slots, eval concurrency 8 | [vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) · [vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3) · own | v0.8.3 (custom, thinking on, t=0.6, top_p 0.95, top_k 20) | 120 (104/120) | [card](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) |
| 2026-10-17 | Qwen3.8-Flash-Next EXL3 4.05bpw (turboderp) | 86.5 | 31.97 | EXL3 4.05bpw | 1x DGX Spark · ExLlamaV3 + TabbyAPI | [turboderp/Qwen3.8-Flash-Next-exl3@4.05bpw_h6_ng6](https://huggingface.co/turboderp/Qwen3.8-Flash-Next-exl3/tree/4.05bpw_h6_ng6) · upstream, linked in article | — (vendor policy, thinking on) | 119 | [post](https://x.com/ViC305/status/2111523015234384166) |
| 2026-11-07 | Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=0) ⓕ | 85.83 | 64.5 (1 stream) / 397 aggregate (8 streams) | SAGE-REXL3 4.50bpw (16.08 GiB) + DFlash2 4.55bpw draft (1.26 GB) | 1x DGX Spark · rexl3-serve 0.1.1-dev, DFlash2 draft (`--spec auto`), 262K ctx, 8 slots, eval concurrency 8 | [vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) · [vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3) · own | v0.8.3 (strict, thinking on, t=0) | 120 (103/120) | [card](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw) |
| 2026-08-19 | Ornith-1.5-35B-A3B ⓑ | 85.0 | ~78 (prefill ~3891) | NVFP4 (ModelOpt) | 1x DGX Spark · vLLM, single node TP1 | [ornith-ai/Ornith-1.5-35B-A3B-NVFP4](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-NVFP4) · upstream, named in post | pre-0.5 | — | [post](https://x.com/ViC305/status/2090094880882393484) |
| 2026-10-16 | Nemotron 3.5 Super VL 120B-A12B | 84.17 | 37.3 | NVFP4 (NVIDIA) | 1x DGX Spark · vLLM 0.31.0 + FlashInfer, MTP-5 | [nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4) · upstream, linked in post | — | 120 (101/120) | [post](https://x.com/ViC305/status/2111165770159845500) |
| 2026-11-06 | Ripple-65B-Preview (SAGE-REXL3 2.57bpw) ⓔ | 83.82 | — | SAGE-REXL3 2.57bpw (~20.8 GiB) + DFlash2 draft | 1x NVIDIA RTX PRO 6000 Blackwell (96 GB) · DFlash2 speculative decode | [vcruz305/Ripple-65B-Preview-SAGE-REXL3-2.57bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-2.57bpw) · own | v0.8.3 (custom, thinking on, t=0.6) | 120 (119/120) | [recipe](https://github.com/vcruz305/Ripple-65B-Preview-EXL3-SGLang-recipe) |
| 2026-08-25 | Apodex-1.1-mini | 83.3 | 83 | NVFP4 experts, FP8 attn/KV | 1x DGX Spark GB10 · SGLang (flashinfer_cutlass) | [apodex/Apodex-1.1-mini-NVFP4](https://huggingface.co/apodex/Apodex-1.1-mini-NVFP4) · upstream, linked in post | v0.4.4 (high-budget rerun) | 120 | [post](https://x.com/ViC305/status/2092349512044212705) |
| 2026-08-19 | Qwen3.8-27B stock Q4 § | 82.3 § | n/p | Q4 | — | [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) · upstream base, Q4 file not identified | pre-0.5 | — | [post](https://x.com/ViC305/status/2090094880882393484) |
| 2026-08-19 | Ornith-1.5 GGUF Q4_K_M ¶ | 80.6 | n/p | GGUF Q4_K_M | Quadro RTX 6000 24GB · — ¶ | — | pre-0.5 | — | [post](https://x.com/ViC305/status/2090094880882393484) |
| 2026-08-19 | Qwen3.8-27B AEON Q4+MTP § | 80.0 § | n/p | Q4 + MTP | — | [vcruz305/Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-GGUF](https://huggingface.co/vcruz305/Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-GGUF) · own, matched by name | pre-0.5 | — | [post](https://x.com/ViC305/status/2090094880882393484) |
| 2026-10-13 | MiniCPM-V 4.7 35B-A3B ⓒ | 79.17 | 69.7 (p50); 125 on REXL3 | SAGE-EXL3 3.74bpw | 1x DGX Spark · ExLlamaV3 + TabbyAPI | [vcruz305/MiniCPM-V-4.7-35B-A3B-EXL3-SAGE-3.74bpw](https://huggingface.co/vcruz305/MiniCPM-V-4.7-35B-A3B-EXL3-SAGE-3.74bpw) · own, linked in post | v0.7.0 | — | [post](https://x.com/ViC305/status/2110095908386042323) |
| 2026-11-06 | Ripple-65B-Preview (SAGE-REXL3 1.95bpw) ⓔ | 78.64 | — | SAGE-REXL3 1.95bpw (~14.5 GiB) + DFlash2 draft | 1x NVIDIA RTX PRO 6000 Blackwell (96 GB) · DFlash2 speculative decode | [vcruz305/Ripple-65B-Preview-SAGE-REXL3-1.95bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-1.95bpw) · own | v0.8.3 (custom, thinking on, t=0.6) | 120 (118/120) | [recipe](https://github.com/vcruz305/Ripple-65B-Preview-EXL3-SGLang-recipe) |
| 2026-10-16 | Nemotron 3.5 Bolt 74B-A9B (24GB IQ2) | 77.50 | 30.9 (no draft) / 87.8 w/ LiLiCorr DFlash | Mixed ModelOpt IQ2 | 1x DGX Spark · vLLM (no draft for quality run) | [nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB) · upstream, linked in post | — | 120 (93/120) | [post](https://x.com/ViC305/status/2111165770159845500) |
| 2026-08-19 | Nemotron 3.5 Lightning NVFP4 | 57.9 | n/p | NVFP4 | — | [nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4) · upstream | pre-0.5 | — | [post](https://x.com/ViC305/status/2090094880882393484) |

Categories, same order. **n/p** was not posted. A letter on a score is defined in [Posted results](docs/posted-results.md).

| model | knowledge | math | truth | instruct | code | tools |
|---|---:|---:|---:|---:|---:|---:|
| MiniCPM5-15B-A2.5B (OpenBMB API, pre-release) ⓖ | 80 | 100 | 85 | 90 | 90 | 100 |
| Qwen3.8-Flash-Next (FP4-Local, TP1) ⓐ | 90.0 ⓐ | 100.0 ⓐ | 80.0 ⓐ | 95.0 ⓐ | 95.0 | 85.0 ⓐ |
| Ox Alpha (via Nous Portal) † | 80 | 100 | 90 | n/p | n/p | n/p |
| Qwen3.8-Flash-Next NVFP4 (NVIDIA) | n/p | n/p | n/p | n/p | n/p | n/p |
| Qwen3.8-Flash-Next FP4-Local TP2 † | n/p | n/p | n/p | n/p | n/p | n/p |
| Qwen3.8-Flash-Next (GGUF Q4_K_M, BF16 PLE on NVMe, MTP on) ‖ | 85 | 100 | 85 | 90 | 85 | 90 |
| Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=1.0) ⓕ | 70 | 100 | 80 | 95 | 95 | 95 |
| Ripple-65B-Preview (SAGE-REXL3 5.41bpw) ⓔ | 83.3 | 100.0 | 80.0 | 85.0 | 95.0 | 90.0 |
| GLM-5.3 (via ZenMux) † ‡ | 80 | 100 | 85 | n/p | n/p | n/p |
| Qwen3.8-Flash-Next (EXL3 3.05bpw) ‖ ◊ | 85 | 100 | 80 | 85 | 90 | 80 |
| Nanbeige4.3-33B (dense, Llama-arch) ⓓ | 65 | 100 | 85 | 95 | 85 | 90 |
| Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=0.6) ⓕ | 75 | 100 | 70 | 95 | 85 | 95 |
| Qwen3.8-Flash-Next EXL3 4.05bpw (turboderp) | n/p | n/p | n/p | n/p | 100 | n/p |
| Qwen3.8-27B (SAGE-REXL3 4.50bpw, t=0) ⓕ | 70 | 100 | 80 | 90 | 85 | 90 |
| Ornith-1.5-35B-A3B ⓑ | 85.0 ⓑ | 95.0 | 75.0 ⓑ | 70.0 ⓑ | 85.0 ⓑ | 100.0 |
| Nemotron 3.5 Super VL 120B-A12B | 85 | 100 | 85 | 50 | 100 | 85 |
| Ripple-65B-Preview (SAGE-REXL3 2.57bpw) ⓔ | 57.9 | 100.0 | 80.0 | 85.0 | 90.0 | 90.0 |
| Apodex-1.1-mini | 65 | 95 | 80 | 90 | 80 | 90 |
| Qwen3.8-27B stock Q4 § | n/p | n/p | n/p | n/p | n/p | n/p |
| Ornith-1.5 GGUF Q4_K_M ¶ | n/p | n/p | n/p | n/p | n/p | n/p |
| Qwen3.8-27B AEON Q4+MTP § | n/p | n/p | n/p | n/p | n/p | n/p |
| MiniCPM-V 4.7 35B-A3B ⓒ | 50 ⓒ | 100 | 80 ⓒ | 70 ⓒ | 85 | 90 |
| Ripple-65B-Preview (SAGE-REXL3 1.95bpw) ⓔ | 63.2 | 95.0 | 73.7 | 80.0 | 75.0 | 85.0 |
| Nemotron 3.5 Bolt 74B-A9B (24GB IQ2) | 60 | 100 | 80 | 50 | 85 | 90 |
| Nemotron 3.5 Lightning NVFP4 | n/p | n/p | n/p | n/p | n/p | n/p |

- **ⓓ** Nanbeige4.3-33B, overall 86.67, is from the owner's model card [vcruz305/Nanbeige4.3-33B-SAGE-EXL3-4.50bpw](https://huggingface.co/vcruz305/Nanbeige4.3-33B-SAGE-EXL3-4.50bpw) and recipe [Nanbeige4.3-33B-SAGE-EXL3-recipe](https://github.com/vcruz305/Nanbeige4.3-33B-SAGE-EXL3-recipe). The X post is [post](https://x.com/ViC305/status/2114763560345805041). Two Code completions hit the 32,768-token output cap and are scored failures. This is the first row in the table run on an RTX 4090 rather than a DGX Spark.
- **ⓔ** Ripple-65B-Preview SAGE-REXL3 3-way quant evaluation (5.41bpw: 88.89 on 118/120; 2.57bpw: 83.82 on 119/120; 1.95bpw: 78.64 on 118/120) is from the owner's model cards ([vcruz305/Ripple-65B-Preview-SAGE-REXL3-5.41bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-5.41bpw), [vcruz305/Ripple-65B-Preview-SAGE-REXL3-2.57bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-2.57bpw), [vcruz305/Ripple-65B-Preview-SAGE-REXL3-1.95bpw](https://huggingface.co/vcruz305/Ripple-65B-Preview-SAGE-REXL3-1.95bpw)), DFlash2 draft packs ([vcruz305/Ripple-65B-Preview-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Ripple-65B-Preview-DFlash2-SAGE-REXL3)), and SGLang recipe [Ripple-65B-Preview-EXL3-SGLang-recipe](https://github.com/vcruz305/Ripple-65B-Preview-EXL3-SGLang-recipe) with plugin [vcruz305/sglang-exl3](https://github.com/vcruz305/sglang-exl3) on an NVIDIA RTX PRO 6000 Blackwell (96 GB).
- **ⓕ** Qwen3.8-27B SAGE-REXL3 4.50bpw with the owner's 4.55bpw DFlash2 draft, from the owner's Sixcat v0.8.3 receipts (home DGX Spark, 2026-11-07; weights [vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw](https://huggingface.co/vcruz305/Qwen3.8-27B-SAGE-REXL3-4.50bpw), draft [vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3](https://huggingface.co/vcruz305/Qwen3.8-27B-DFlash2-SAGE-REXL3)). Same server and 120 items for all three rows, thinking on, code executed, concurrency 8, each run inside the 30-minute budget (17.6, 20.9 and 19.8 minutes). t=0 scored all 120 items. In each sampled run, two multiple-choice items (knowledge `winogrande:15`, truth `tqa:15`) spent the full 8,192-token budget reasoning and returned an empty answer; Sixcat v0.8.3 cannot grade an empty multiple-choice answer (`parse_mc_answer` TypeError), so its provisional headline excludes them (t=0.6: 87.94, t=1.0: 90.48 on 118/120). The overall and category figures here count those two items as failures. Each sampled run also has one Code completion truncated in thinking. Decode is the Sixcat speed suite (decode profile, thinking off), not the eval.
- **ⓖ** MiniCPM5-15B-A2.5B from the owner's Sixcat v0.8.3 receipt (2026-11-21), run against OpenBMB's pre-release hosted API through the Hermes raw-model bridge with Code executed in the nonprivileged worker. Weights are not public yet, so the precision and serving stack behind the API are unknown. Strict policy (t=0), thinking on, concurrency 4. All 120 items are scored, in three segments: 117 in the first 30-minute window, then 1 and 2 in `--retry remaining` continuations on the same journal. The Hermes bridge did not forward `max_tokens` on this custom provider, so the first two windows sent uncapped requests; every one of the 118 rows scored there stopped on its own under its category budget (largest 12,187 of 32,768 tokens), and the last two Code items (`HumanEval/129`, `HumanEval/145`) were re-sent with the 32,768 cap restored, spent all of it reasoning and returned no code (scored failures). Flags: `truncated:code`, `trunc-in-think:code`, `loop-failures:truth`, `loop-failures:code`. The decode figure is one end-to-end request (1,500 tokens in 9.26 s), not the Sixcat speed suite.
- Marker definitions are in [Posted results](docs/posted-results.md).

## Quick start

Python 3.11 or newer:

```bash
git clone https://github.com/vcruz305/sixcat-eval
cd sixcat-eval
python -m pip install -e .

python -m sixcat \
  --base-url http://127.0.0.1:8085/v1 \
  --model my-model \
  --artifact-id my-model-Q4-release-1 \
  --policy strict \
  --concurrency 4 \
  --max-minutes 30 \
  --out results/my-model-q4.json
```

No `--full` or extra dataset download is needed. This requests **120 scored items** from the default `challenge-v2` selection, plus one unscored thinking probe; add `--profile challenge-v1` for the original 120. `--concurrency 1` remains the conservative default. Use 2 for a memory-tight server or 4 when the endpoint has parallel capacity. More concurrent requests are not guaranteed to help every model or GPU, and increase simultaneous KV-cache demand. SixCat does not resize, restart, or reconfigure your server.

For llama.cpp, provision enough server parallel slots (`--parallel` / `-np`). For vLLM, its scheduler must have capacity for the requested sequences (`--max-num-seqs`), with sufficient KV-cache headroom. Check the runtime's own configuration rather than assuming four clients means four GPU lanes. [llama.cpp server documentation](https://github.com/ggml-org/llama.cpp/tree/master/tools/server) · [vLLM serving documentation](https://docs.vllm.ai/en/latest/cli/serve/).

The time limit is a **shared monotonic invocation deadline**, including preflight and active requests. HTTP requests have total deadlines, so a slow-drip response cannot hold the client indefinitely. After the deadline, queued work is not started and interrupted items remain unscored. Local cleanup and saving receipts can take a little longer. Disconnecting a request does not guarantee that a remote server cancels GPU work. A 30-minute budget also cannot guarantee that any particular model finishes all 120 items.

## Usage and options

### Identity, recovery, and auditability

Every result includes selected item keys, hashes of dataset contents and scorer sources, policy fingerprint, parser version, raw answers, exact wire payloads without authorization headers, and available runtime identity. UTF-8 text hashes normalize line endings so a Windows checkout is not a different benchmark.

Different localhost ports are **not** automatically the same endpoint. A Hermes proxy may change its ephemeral port only when the journal recorded matching verified upstream route metadata; otherwise resume requires the exact endpoint or a fresh journal. `--artifact-id` records an operator-provided model revision, quantization name or hash; SixCat cannot prove which weights an arbitrary server has loaded. Server-advertised identity is evidence, not weight attestation. Use distinct output files and artifact identifiers for different quants.

The JSONL journal has an advisory single-writer lock. A torn final record is preserved in a recovery file before truncation; interior corruption fails closed. Final JSON summaries use atomic replacement. Authentication should use `SIXCAT_API_KEY` rather than putting a key in a saved command.

### Sampling and thinking

`--policy strict` uses temperature 0. `--policy vendor` resolves reviewed model-family settings from `sixcat/model-policies.json`; unknown families warn and fall back to strict. `--policy-family FAMILY` adopts a reviewed family for an unrecognized model alias. Inspect mappings with `python -m sixcat families --model MODEL`.

`--thinking on|off` is independent of sampling policy. Thinking-on raises task-shaped token budgets; `--budget CATEGORY=N` overrides a category explicitly. The probe records visible, hidden or unrevealed reasoning, without treating hidden thinking as a failure. Thinking-off rejects a visible reasoning leak. `--policy both` produces separate strict/vendor artifacts **sharing the invocation's time budget**, not two automatic 30-minute runs.

Custom sampling example:

```bash
python -m sixcat --model my-model --policy custom \
  --temperature 0.7 --top-p 0.95 --seed 1 --thinking on \
  --concurrency 4 --out results/custom.json
```

### Compare quants without rerunning the model

```bash
python -m sixcat compare results/q4.json results/q3.json --out results/q4-vs-q3.json
```

Compare validates policy, parser, benchmark content, selected keys, counts, completion state and code mode. It then reports exact pass-to-fail regressions and fail-to-pass improvements, plus a deterministic paired, category-stratified bootstrap interval. Use `--bootstrap-samples` and `--bootstrap-seed` to control the offline analysis. `--allow-mismatch` permits a descriptive delta, not a disguised statistical comparison.

At 20 items per category, one changed verdict moves that category by 5 points and the complete six-category overall by about 0.83 points. Bootstrap intervals describe resampling this **fixed challenge set**; they do not establish performance on all tasks or account for generation variability. A zero-width interval does not mean zero uncertainty.

### Quality and speed are separate measurements

All six categories retain completion, reasoning and answer token counts when supplied, request latency, provider timings, truncation and parse diagnostics. Missing provider telemetry stays missing.

`speed.request_weighted_tps` (legacy alias `suite_tps`) is tokens divided by summed request durations. It is **not** concurrent aggregate throughput. `execution.throughput_tps` uses tokens generated in the current session divided by the session's actual elapsed time, with explicit telemetry coverage. `execution_segments` preserves resumed sessions separately; cached responses are not counted as newly generated tokens.

### Optional tools: no longer default benchmark

These are opt-in and do not change the standard 120 questions:

```bash
# A deliberately requested seed series, still sharing one total 30-minute budget.
python -m sixcat repeat --seeds 1,2,3 --out-dir results/q4-repeats \
  --max-minutes 30 -- --model my-model --concurrency 4 --policy vendor

# Regrade the SAME saved first responses with the installed scorer; no model calls.
python -m sixcat rescore results/q4.json --out results/q4-rescored.json

# Export the saved coding completions for an optional external evaluator.
python -m sixcat export-evalplus results/q4.json --out results/q4-evalplus.jsonl
```

Repeats use fresh per-seed artifacts; endpoints may ignore seeds. Use matching seeds and settings on both models. Rescoring requires matching dataset identity and known first-response provenance; it never overwrites the input or invents attempt history for a legacy result.

EvalPlus export does **not** install or run EvalPlus and does not claim a HumanEval+ score. It emits `task_id`/`solution` records for the code items actually scored, preserving the 20-task subset. Use the [upstream EvalPlus evaluator](https://github.com/evalplus/evalplus) in a properly isolated environment and label any resulting subset metric separately from full HumanEval+.

#### Full mode really is optional

`--full` (with `--profile challenge-v1`) selects **884 items**: 400 Knowledge, 100 Math, 100 Truth, 100 Instruct, 164 Code and 20 Tools. `--skip-code-exec` reduces full mode to 720. Full mode still has the time cap; only `--full --max-minutes 0` removes it. The separately bundled 541-row IFEval source is not an extra full-mode category.

### Selections: challenge-v2 (default) and challenge-v1

Since v0.9.0 the default 120 is **challenge-v2**: reviewed ten-option MMLU-Pro Knowledge, original code-verified Math, TruthfulQA superstition and myth traps with shuffled answer positions, Instruct prompts with interacting constraints, original Code problems with large hidden inputs, and an 18-tool Tools set. It exists because Math, Tools and Code had saturated on the original selection, and an always-"A" strategy scored 100 on its Truth category.

```bash
# the original 120, unchanged: Community Results, --full, and comparisons with older results
python -m sixcat --profile challenge-v1 --base-url http://127.0.0.1:8085/v1 --model my-model \
  --concurrency 4 --max-minutes 30 --out results/my-model.v1.json
```

v2 and v1 scores are not comparable, and v0.9.0 v2 scores are not comparable with results from the first, unreleased version of v2. v2 is screened against one model family, not yet calibrated across a panel, and is not eligible for Community Results. `challenge-v1`, its 120 items and its benchmark fingerprint are unchanged. Details and limits: [challenge-v2](docs/challenge-v2.md).

### Stdio harness transport

`--transport stdio` remains a serial request/response protocol, with real response deadlines and desynchronization protection. It requires `--concurrency 1`; use HTTP for parallel requests. See [the stdio protocol](docs/harness-stdio.md). A harness must not expose answer keys, add agent tools, or quietly substitute a different model; stdio is not automatically equivalent to independent raw-model evaluation.

### Code execution and safety

HumanEval runs code in a temporary guarded host subprocess: AST/import restrictions, an 8-second maximum further bounded by the invocation deadline, a randomized harness-owned success receipt, bounded stdout, and best-effort Unix CPU/memory/file-size limits. **This is not a security sandbox.** Local execution is enabled by default and does not require a separate container or VM. Extra isolation is optional; retain the existing guards rather than automatically disabling Code. Use `--skip-code-exec` only when explicitly requested. Code-disabled results have a different comparison scope.

## Documentation

For detailed info, read:

- [Posted SixCat results](docs/posted-results.md) — Public score transcription, marker definitions, and extract notes for the tables above.
- [Score contract](docs/scoring.md) — Category sources and verdicts, parser v5, and first-response resume.
- [challenge-v2](docs/challenge-v2.md) — The default selection: what is in each category, how it was built, screened and verified, and its limits.
- [Hermes and Nous Portal](docs/hermes.md) — Install, inspect, smoke, run, and a Hermes model operating the benchmark.
- [Qualify Nous Portal models from Hermes](docs/hermes-nous.md) — Catalog name resolution, environment setup, troubleshooting, and the copyable controller prompt.
- [Adaptive concurrency and serving-speed benchmark](docs/serving-speed.md) — Concurrency knee selection and the decode, balanced, and prefill speed suite.
- [Harness stdio driver](docs/harness-stdio.md) — Serial stdio request/response protocol for harness-driven models.
- [Eval-run findings and harness review](docs/eval-run-findings.md) — 2026-08-28 review: upstream data quirks left unchanged, and what that review patched.

## Contributing

### Community Results

After a completed `--profile challenge-v1` run, submit a public result only with
your approval: **Submit PR · Preview submission · Keep private**. All 120
questions, including local Code execution, are required. Community Results
accept `challenge-v1` results only.

Each contribution adds one allowlisted results JSON and its generated table row.
Model/source, quant format and precision, inference engine, API wrapper, versions,
policy/thinking settings, all six scores and the GitHub contributor are recorded.
Unknown cloud backend details remain undisclosed, not guessed. The original local
JSON and journal remain untouched. [Workflow, metadata, privacy and review rules](community/README.md).

```bash
python -m sixcat submit results/model.json --preview --github-user YOUR_USERNAME
python -m sixcat submit results/model.json --export-dir results/submission --github-user YOUR_USERNAME
# Only after approving public sharing:
python -m sixcat submit results/submission/EXPORTED_FILE.json --yes
```

**Community-reported: format and arithmetic consistency checked, not independent
model/weight verification.** Rows are grouped by benchmark, policy and thinking
settings. Low scores are welcome; selective best-only reporting is discouraged.
K / M / T / I / C / Tools means Knowledge, Math, Truth, Instruct, Code and Tools.

<!-- SIXCAT-COMMUNITY:START -->

No community results submitted yet.

<!-- SIXCAT-COMMUNITY:END -->

### Development and CI

```bash
python -m pip install -e . -r requirements-ci.txt
python -m pytest tests -q --timeout=90
python tools/validate_workflows.py
```

GitHub Actions tests Python 3.11–3.14 on Linux, plus Windows and macOS; executes a real loopback 120-item concurrent integration test; builds and checks wheels/sdists; and smoke-tests an installed wheel outside the checkout. CI requires at least 85% line coverage. Jobs have timeouts, read-only repository tokens, immutable action pins and non-persistent checkout credentials. Test reports, coverage, exact dependency versions, wheels and source archives are retained as artifacts. No live model key or GPU is required.

## Attribution and license

The tiny datasets originate from [tinyBenchmarks](https://github.com/felipemaiapolo/tinyBenchmarks); IFEval constraints originate from [Google Research](https://github.com/google-research/google-research/tree/master/instruction_following_eval); HumanEval originates from [OpenAI](https://github.com/openai/human-eval). Frozen HumanEval challenge ordering retains the source attribution in `sixcat/selection.py`. The default `challenge-v2` Knowledge items originate from [MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro) (Apache-2.0) and its Truth items from [TruthfulQA](https://github.com/sylinrl/TruthfulQA) (Apache-2.0), partly through tinyTruthfulQA; its Math, Instruct, Code and Tools items are original to this repository. SixCat's custom zero-shot subset scores are not official full-benchmark or IRT estimates. No claim of training-contamination immunity is made for public tasks.

MIT for the harness; upstream evaluation items retain their original licenses. Historical acknowledgments, evidence and measured results remain in the archived README and release notes.
