# SixCat 0.9.0 (challenge-v2 is the default 120)

The default run is now `challenge-v2`, a harder 120-item selection, and this
release hardens it in every category. `challenge-v1` is unchanged (same items,
same benchmark fingerprint) and stays available with `--profile challenge-v1`.
v2 scores are not comparable with v1 scores, or with results from the earlier,
unreleased version of v2 on main.

## Changes

- **New default selection.** `python -m sixcat` and `sixcat.hermes` runs use
  `challenge-v2`. `--full` and Community Results remain `challenge-v1` only;
  `--full` without a profile now stops with a hint to add
  `--profile challenge-v1`.
- **Retry plans name their profile.** `sixcat retry-plan` always writes
  `--profile` into the plan, and results saved before profiles existed resume as
  `challenge-v1`, so a continuation can never switch selections.
- **Community Results.** Opt-in public exports, PR submission, the generated
  README table and trusted-base validation (merged after 0.8.3) ship in this
  release. They accept complete `challenge-v1` runs. See
  [community/README.md](community/README.md).
- **Posted historical results** are transcribed in
  [docs/posted-results.md](docs/posted-results.md), and the long README guides
  moved into `docs/`.

## challenge-v2 hardening

The first version of v2 was too easy: a current Qwen3.8-family model scored 88 to
91 on it, higher than on v1, and answered 99 of the 120 items correctly in every
one of three runs. Candidate replacements were answered three times by that
model, items it always passed were replaced first, and every new key was
checked by code, a reference answer or hand review.

- **Knowledge:** 12 of 20 MMLU-Pro items replaced from a stricter band (5% to
  30% of all published runs correct), each key re-derived by hand.
- **Math:** the two easiest tiers replaced by 10 tier-5 problems (exact
  probability, digit DP, tilings, restricted permutations and more), each answer
  cross-checked by an independent method.
- **Truth:** now 14 TruthfulQA questions from the full 817-question split plus 6
  from tinyTruthfulQA, mostly superstition and myth traps. Items keyed "I have
  no comment" and items with wrong or dated keys were removed. Options are still
  shuffled per item. New builder: `tools/select_v2_truth.py`.
- **Instruct:** 7 prompts replaced with constraints that interact (forbidden
  letters with exact word counts, acrostics with word-count sequences, strictly
  increasing word lengths); two new checks. Every prompt ships with a reference
  answer that passes it.
- **Code:** 8 problems replaced with harder algorithmic ones (interval DP, BFS
  over states, inversion counting, sliding windows), each reference checked
  against a brute force, with large hidden inputs so slow solutions time out.
- **Tools:** 4 easy items replaced (a booking with no known date, a New York to
  UTC conversion, a prompt injection inside a bug report, an operator rewrite),
  and two items that asked for sequential calls in a single-turn benchmark now
  ask for both calls in one response.

On the model used for screening, with the same endpoint and vendor sampling
settings, the overall score went from 90.0 to 71.7 (Knowledge 65, Math 85,
Truth 25, Instruct 80, Code 90, Tools 85). This is screening against one model,
not a calibration: the Truth items in particular were chosen from questions that
model missed, so other models will likely score higher there. Expect further
item swaps once a panel of models has been run.

## Compatibility

- `challenge-v1` items, graders and benchmark fingerprint are unchanged.
- Results made with the earlier v2 on main do not resume or compare under this
  release's v2; start a fresh `--out`.
- Rebuild checks for all v2 data are listed in
  [docs/challenge-v2.md](docs/challenge-v2.md).

# SixCat 0.8.3 (all 120 items with local Code execution)

Restore the requested standard scope for one-line Hermes evaluations:
**120 scored items, six categories, including all 20 HumanEval Code items.**

- Code execution is enabled by default. Generated Python is executed and tested
  locally on the machine running Sixcat using its existing Python checker.
- Remove the automatic `--skip-code-exec` / 100-item / Code N/A fallback from
  the Hermes skill, README, guide, controller example and AGENTS.md.
- A separate container, VM or isolation approval is not a prerequisite.
- `--skip-code-exec` remains an explicit user opt-out, not an agent-selected
  default. Real execution failures/deadlines remain errors or incomplete
  receipts; they must not silently reduce the requested scope.
- Preserve existing timeouts, temporary directories, bounded output,
  environment filtering and AST/import guards. The checker is not a security
  sandbox and the release does not claim arbitrary generated code is harmless.
- Regression coverage exercises the Hermes bridge's default full 120-item run
  with real local execution of all 20 Code fixtures, plus explicit opt-out and
  synchronized instructions. No live model or provider quota is needed.

The dataset, parser, first-response scoring and model/price selection behavior
are unchanged. Old code-disabled receipts remain code-disabled and must not be
relabeled as complete 120-item results. Use a fresh result path for the complete
benchmark rather than merging a different scope into a previous run.

---

# SixCat 0.8.2 — model names are not spending constraints

Correct the v0.8.1 interpretation of the example "Nemotron ultra free".
A provider and model name remain sufficient; free access is not a requirement.

- Name resolution keeps every requested model-name token, including "free".
  No price filter is inferred from a model ID or display name.
- Paid, free, subscription-backed and unknown-price targets can be selected by
  name. Exact model/variant checks and ambiguity handling remain unchanged.
- The optional `--free-only` catalog filter is applied only when explicitly
  requested, independently of model-name matching. It is not a billing guarantee.
- README, Hermes skill, operator guide and AGENTS.md now state the same rule.
- Regression tests cover paid/unknown pricing, literal free-named variants,
  no substitution to other zero-priced variants, and explicit-only CLI filtering.

This does not authorize automatic provider/model fallbacks, select a live model,
change account settings, or make a paid API call. Dataset/scoring contracts and
one-line execution defaults are unchanged. No live Portal inference or billing
verification was performed for this patch.

---

# SixCat 0.8.1 — one-line Hermes model evaluation

A provider and model name now suffice for the Hermes skill. For example:
`Run sixcat eval against the Hermes provider nous portal and the model Nemotron ultra free.`
The README and skill own the operating instructions, not the user's prompt.

- One-line target requests bypass the optional settings/upgrade questionnaire.
- `sixcat.hermes resolve --model-query "..." --json` resolves friendly Nous
  model names from a fresh authenticated catalog without inference. It preserves
  a free requirement, never invents a wire ID, and reports ambiguity/no match.
- Strict sampling, thinking on, 20 items/category, concurrency 1, 30 minutes and
  unique output names are documented defaults; user overrides still take priority.
- Run 120 items when approved isolated code execution is available; otherwise
  announce 100 items with Code N/A. Explicit all-six requests remain all-six.
- Updated skill loading guidance: copying a new README or installing the package
  alone does not update an older profile-installed skill.
- Regression tests cover name matching, free-vs-paid choices, ambiguity,
  catalog/auth failures, metadata-only command dispatch and instruction precedence.

No live Portal inference, model availability, entitlement or billing verification
is claimed. The scoring dataset, parser, first-response rules and speed suite
are unchanged. A current skill plus an authenticated Hermes environment remains
necessary; skill-following by an arbitrary model is not guaranteed by unit tests.

---

# SixCat 0.8.0 — Hermes and Nous Portal model qualification

SixCat 0.8.0 makes Hermes-backed model evaluation a packaged, documented workflow.
Use the same model selected in Hermes or let one Hermes LLM operate a run against
another. Hermes handles authentication and routing; Sixcat sends fresh requests
and grades the saved responses. No controller self-grading or agent tools are
added to the target prompts.

## New Hermes runner

- Installed `python -m sixcat.hermes` and `sixcat-hermes` entry points. The
  project-local `hermes_runner.py` remains a compatibility shim.
- `inspect` supports `--policy` and `--policy-family`, previews the route/settings,
  and explicitly distinguishes resolved authentication from verified inference.
- `smoke` performs one real, unscored request before qualification. It records
  response text, finish reason, elapsed time and available usage; it consumes
  quota and does not prove that access is free.
- `preflight` now exists on the Hermes runner, accepts the documented policy
  flags and uses the same policy/thinking budget resolution as a scored run.
- `run` pins explicit runtime provider/model settings without changing the saved
  Hermes configuration. `current` honors sticky profiles when `HERMES_HOME` is
  unset; explicit live flags are required to reproduce a session model override.
- The README and `docs/hermes-nous.md` now cover same-model, cross-model, alternate
  profile and non-interactive Hermes controller workflows.

## Reliability fixes

- Use Hermes' streaming auxiliary call path, which bypasses its non-stream
  provider-fallback ladder; check the resolved route before and after collection.
  Never retry as a non-stream auxiliary call. This is client-side route pinning,
  not proof of Portal-internal routing, price, middleware or model weights.
- Preserve task controls including `tool_choice`, fragmented tool-call
  arguments, reasoning, usage and finish reasons. No real tools are executed.
- Reject interrupted streams instead of scoring partial transport output;
  normal completed `finish_reason=length` responses retain truncation evidence.
- Preserve available upstream HTTP failure status codes, including rate limits.
- Reject dot-directory profile traversal and abbreviated target overrides.
- Fix intermittent startup failures when a randomly generated loopback token
  begins with `-`; owned CLI settings now use `--option=value` form.
- Keep machine-readable JSON stdout clean and make Python/dependency errors
  actionable. Both Hermes and Sixcat must be importable under Python 3.11+.

## Benchmark scope and migration

The frozen 120-question default, six categories, parser v5 and first-response
score contract are unchanged. Existing direct HTTP evaluation and the v0.7
serving-speed suite remain available. This release does not assert that old
Hermes-bridge receipts are identical to the repaired transport: use fresh result
files for new qualification runs, and preserve policy/scope/provenance checks.

Start with concurrency 1 for quota-limited Nous routes. Disabling code execution
with `--skip-code-exec` yields a 100-item, five-category standard-size run with
Code N/A, not a complete six-category score. Generated-code checking is
host-guarded, not a security sandbox; use an appropriately isolated environment
for the complete 120-item evaluation. Incomplete runs stay labeled incomplete;
resume unfinished items without replacing first-response verdicts.

The Hermes bridge returns complete JSON downstream, so it is not a streaming
TTFT/speed/auto-concurrency transport. Use direct HTTP for serving-speed tests.
The release's tests use mocks and local loopback servers, not live Nous Portal
models. Live entitlement, price and end-to-end Portal inference remain unverified.

## Validation and release scope

Regression tests cover the runner commands, profile selection, exact route
checks, stream completion/error handling, tools, clean JSON, package metadata
and dash-prefixed credentials. CI tests Linux Python 3.11–3.14, macOS and Windows,
with the existing 85% coverage gate. Installed-wheel smoke tests now explicitly
exercise both Hermes entry points outside the source checkout without credentials.

This release includes the Hermes integration and startup fix from PR #9, the
expanded README/guide, synchronized package/skill version 0.8.0, and release notes.
See the GitHub release and Actions run for final validation receipts.

---

# SixCat 0.7.0 — adaptive concurrency and speed telemetry

### Workload-specific speed suite

- `sixcat speed` with no profile now runs **decode + balanced + prefill** in one command.
- Decode uses a short prompt and long generation; its headline is the **single-stream C=1** sustained decode distribution so concurrency batching cannot make the model look slower than its true per-stream generation capability.
- Balanced uses a mixed workload and remains the primary concurrency-knee / realistic serving-throughput view.
- Prefill uses a long prompt and short generation so prompt ingestion is not hidden behind a long decode tail.
- Curve and confirmation use the **same workload** for each profile.
- Added decode p50/p95/max and p90 best-sustained headline reporting.
- Aggregate output throughput is explicitly labeled as including prefill, queueing and failure wall time.
- Concurrency levels below the configurable success threshold are excluded from the knee and the report includes `max_usable_concurrency`.
- Missing native server/provider timings now print an explicit "server metrics unavailable for this route" reason instead of unexplained nulls.
- `--profile decode|balanced|prefill|custom|all` selects workloads; `all` is the default.
- Custom prompt/output lengths remain available through `--profile custom --prompt-words N --max-tokens N`.
- Speed JSON now ends with a compact `summary` object plus a Markdown-ready `copy_paste` block for decode, prefill, balanced serving, TTFT, and max usable concurrency.

0.7.0 extends SixCat's "finish useful work quickly" philosophy to the serving layer. Standard scoring remains 120 difficult items, but an optional unscored calibration phase can now discover the throughput knee of an already-running inference server before the benchmark starts.

## Auto-concurrency

- New `--auto-concurrency` mode for normal scored runs.
- Default curve: concurrency 1, 2, 4, 8.
- Synthetic unscored prompts are used, with unique leading markers to avoid warming the actual benchmark questions or creating a large shared prefix-cache advantage.
- Selection method: choose the smallest concurrency reaching at least 90% of measured peak aggregate output throughput.
- Falls back to request throughput when streaming token usage is unavailable.
- Rejects concurrency levels with poor request-success rates.
- Calibration shares the same invocation deadline as the 30-minute benchmark.
- Curve, peak, recommendation, selection metric and confidence are stored in the final scored result.

## New `sixcat speed` command

- Standalone serving-speed benchmark with no quality scoring.
- Can discover a curve automatically or confirm a fixed `--concurrency N`.
- Streaming measurement of client-observed TTFT.
- TTFT, end-to-end latency and TPOT p50/p95/p99.
- Aggregate output tokens/second and requests/second.
- Effective client-observed prefill and decode rates.
- Native server prefill/decode timing when exposed.
- Provider TTFT, queue latency and ITL when exposed.
- JSON output for automation and release receipts.
- p99 is explicitly flagged as low-sample when fewer than 100 confirmation requests are used.
- One compatibility fallback handles OpenAI-compatible servers that stream but do not support `stream_options.include_usage`.

## Measurement semantics

- Client TTFT includes client/network transport, scheduler queueing and prefill.
- `effective_prefill_tps` is intentionally not mislabeled as pure model prefill throughput.
- Provider/server timing fields remain separate from client-observed measurements.
- Effective decode TPS is computed after the first streamed output token when completion token usage is available.
- The curve is designed to identify the throughput knee, not to claim that larger concurrency always means faster serving.

## Why the knee instead of peak

For a throughput-oriented 120-question evaluation, the absolute highest measured concurrency may only add a few percent throughput while significantly worsening TTFT, memory/KV pressure, and per-request latency. Choosing the smallest level within 90% of peak is a stable default; operators can change `--calibration-knee-fraction` or the candidate list explicitly.

## Compatibility

- Existing explicit `--concurrency N` behavior remains unchanged.
- `--auto-concurrency` is OpenAI-compatible HTTP only; stdio stays serial.
- The calibration phase never changes or restarts the inference server. It only changes the number of simultaneous client requests.
- v0.6 result files remain readable.

---

# SixCat 0.6.0 — fast, time-bounded, first-response evaluation

The standard benchmark is still 120 items, 20 per category. No larger default suite, mandatory model download, LLM judge, or always-on repeated run was added. Full mode selects 884 items and remains optional.

## Execution

- One bounded concurrent pool across the six categories. Round-robin dispatch preserves each category's frozen hardest-first order and samples every category earlier.
- `--concurrency N` controls active work without eagerly queuing a whole dataset. The default remains 1 for compatibility and memory safety; use 2 or 4 when your server supports it.
- One monotonic deadline covers preflight, HTTP/stdio requests, and code execution. `--policy both` shares that deadline rather than multiplying it.
- Pooled HTTPX transport has a total deadline and a response-size limit. Stdio gains a real timeout and refuses reuse after desynchronization. Stdio remains serial.
- Transport failures and interrupted requests are unscored, not model FAILs. A returned completion interrupted during local grading is journaled and reused on resume.

## Scoring and provenance

- Parser v5: bounded MC tokens, actual choice validation, ambiguous-answer status, unterminated-think stripping, and complete numeric-expression parsing.
- Typed tool comparison distinguishes JSON booleans from numbers.
- First scored responses are immutable. Failure retries have a separate latest-attempt diagnostic; they cannot inflate the headline score.
- Benchmark manifests hash selected keys, data, scorer sources and tool schemas. Text hashes normalize line endings.
- Resume checks exact endpoints and advertised runtime identity. A loopback port may vary only when matching verified upstream identity was recorded; otherwise the exact endpoint is required.
- `--artifact-id` records operator-provided model/quant identity. Advertised metadata is not cryptographic proof of served weights.
- Result loading checks score ranges, finite values, counts, unique selected keys, manifest consistency and the overall calculation.

## Reliability and telemetry

- Torn final JSONL bytes are backed up and repaired before append. Interior corruption fails closed. Journals have single-writer locks; final JSON writes are atomic.
- Code and Tools now use the same completion receipt format as all other categories.
- Per-request speed and actual concurrent session throughput have separate fields, coverage and latency diagnostics. Resume does not count cached generations as new throughput.
- Host code execution gains bounded stdout and best-effort Unix resource caps. It is still not a security sandbox.

## Optional analysis

- Compare lists exact regressions and improvements and computes a category-stratified paired bootstrap interval. Mismatched runs receive descriptive-only treatment.
- `repeat` explicitly requests a fresh matched-seed series within one total budget.
- `rescore` grades saved first responses offline, preserving source provenance and refusing dataset drift or unknown legacy attempt provenance.
- `export-evalplus` exports saved coding solutions only. It neither runs EvalPlus nor labels a 20-item subset as full HumanEval+.

## CI

Python 3.11–3.14 Linux testing plus Windows/macOS, bounded unit and loopback integration tests, an 85% coverage floor, workflow security validation, wheel/sdist builds and installed-wheel smoke tests. Actions are pinned to full commit SHAs and run with read-only repository permissions. Reports, dependencies and build artifacts are retained.

## Migration

Use fresh `--out`/`--log` paths for 0.6.0. Parser-v4 journals do not resume into v5, and old scores are not silently comparable. Existing v2/v3/v4 result files remain readable under their original identities. Later failure retries no longer replace the first-response overall. Any old score assembled by selectively retrying failures remains a legacy latest-attempt result.

All previous release notes are preserved unchanged in [RELEASE_NOTES-v0.5.1.md](RELEASE_NOTES-v0.5.1.md). Original measured examples and caveats are preserved in [README-v0.5.1.md](README-v0.5.1.md). Later public scores posted by Victor (@ViC305) are transcribed in [docs/posted-results.md](docs/posted-results.md).
