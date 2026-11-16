# Constraints

What "good enough to ship" means in SimoFlow. Read this before writing code.
**Do not weaken it to make a change pass.**

Written 2026-10-18. Tightening this file should be quiet; loosening it should
be loud.

## The floor — always true, no setup

- No new suppression comments (`# noqa`, `# type: ignore`)
- No unimplemented stubs, no empty `except:`
- No skipped or deleted tests without a reason in the commit message
- No secrets in source
- This file does not get weakened to make a change pass

## Enforced, with numbers

| What | Rule | Proven by | Runs |
|---|---|---|---|
| Lint | Zero errors | `ruff check .` | every change |
| Types | Zero errors across 11 files | `mypy engine/ --ignore-missing-imports` | every change |
| Tests | , zero failures | `pytest tests/ --ignore=tests/test_pipeline.py` | every change |
| Guards are real | **73 of 73** safety guards fail a test when broken | `tools/mutation_sweep.py` | before a release, and CI |
| Nothing destroys a user's clipboard | The pasteboard guard in `engine/inject.py` stays live | covered by the sweep above | every change |

Every row names a command. A row without one is an aspiration, not a constraint.

## Function length

The bar is **30 lines of code**, not 30 lines of file. Four functions exceed 50
lines in total and all four are under 30 lines of code; the remainder is
docstring and comments recording real incidents — the v2.2.1 freeze, eleven
consecutive failed opens, the world-readable boot log. Splitting them would
separate each comment from the code it explains.

| Function | Total | Code | Verdict |
|---|---|---|---|
| `inject.py:paste_text` | 69 | 30 | split once on 2026-10-22 (97 → 69); the rest is contract |
| `audio.py:end` | 52 | 30 | keep — a linear rejection ladder, each step commented |
| `audio.py:_prepare_device` | 55 | 25 | keep — open, retry, give up; the retry is meaningless alone |
| `__main__.py:_tee_logs` | 39 | 12 | split on 2026-10-22; `_Tee` lifted to module level |

Measured with `ast`, 2026-10-22. Re-measure before claiming any of these grew.

## Measured, not yet enforced

| What | Today | Direction |
|---|---|---|
| Line coverage | **not measured** (`pytest-cov` is not installed) | install it, record the number, then it must not fall |
| Microphone open failure rate | **not measured** — run `tools/mic_soak.py` when away from the Mac | record it, then it must not get worse |
| Time to the cursor | 570 ms accurate tier, 110 ms fast tier | must not grow |

## Transcription accuracy — measured 2026-10-22

222 seconds of real speech, 7 cases read from known scripts, 686 known words.
Pinned: accurate tier (large-v3-turbo q5_0), temperature 0.0, warm server.
Number formatting is excluded — whisper writes "7" or "seven" depending on
context, which is a style difference, not a wrong word.

| Pipeline | Median WER | Worst WER | Mean WER |
|---|---|---|---|
| **Whole utterance (what ships)** | **4.03%** | **10.67%** | **4.04%** |
| Split at pauses, pieces joined | 4.03% | 13.33% | 5.15% |
| whisper.cpp's own `--vad` | 4.41% | 13.33% | 5.05% |

Reproduce: `tools/vad_eval.py --server-vad --json out.json tests/cases/*.wav`,
then `tools/vad_eval.py --rescore out.json`. The recordings are gitignored —
`tools/record_cases.py` prints the scripts to read.

**4.03% median is the number to beat.** Any change to the audio path, the model,
the decode settings or the prompt re-runs this set. A change that moves the
worst case is a change that needs a reason.

## Where the wait actually comes from — measured 2026-10-22

From 1,234 real dictations with timings, plus a stage-by-stage run:

| Audio length | Dictations | Median wait | Worst wait | Cleanup changed nothing |
|---|---|---|---|---|
| 0–5s | 245 | 0.5s | 4.0s | 95% |
| 5–15s | 410 | 0.6s | 9.6s | 82% |
| 15–30s | 312 | 1.5s | 8.1s | 69% |
| 30s+ | 267 | 3.3s | **26.7s** | **52%** |

Whisper is **not** the slow stage: 52.1s of audio transcribed in 1,531ms, and
36.9s in 1,380ms. On that second case the cleanup pass took 2,928ms and returned
the input unchanged. **Any future latency work starts at `polish`, not at the
audio path** — and the first question is why a pass that changes nothing in
52% of long dictations is waited for at all.

## How this is enforced

`.claude/skills/verify-changes/check.sh` runs these. The global Stop hook runs
it automatically after any change and reports failures.

- `check.sh --fast` — lint and tests, about 10 seconds. What the hook runs.
- `check.sh` — adds the mutation sweep, several minutes. Run before a release.

The sweep is excluded from `--fast` deliberately: it rewrites source files
while it runs, and a kill mid-rewrite leaves the tree silently sabotaged. That
happened twice on 2026-10-15.

## One honest weakness

Every constraint above is checked by SimoFlow's own tests, which SimoFlow's own
authors wrote. The mutation sweep makes that much stronger than usual, because
it proves the tests actually catch a break rather than merely passing. But there
is still **no outside opinion** in this bar: no vulnerability scan, no benchmark
against a real device, nothing a stranger would recognise.

Nearest useful addition: a dependency vulnerability scan. Nothing at high or
above. It is the cheapest outside check available for a Python project.

## Exceptions

None.
