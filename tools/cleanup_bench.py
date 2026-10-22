#!/usr/bin/env python3
"""Compare cleanup models against your own dictation history.

The cleanup pass is where the latency is. A short clean sentence skips it and
lands in ~550ms; anything with a filler or a repeat pays for a language model,
and that is the 2.8s you feel. So the question worth answering is narrow: for
deleting "um" and fixing punctuation, which model is fastest without being worse?

Benchmarks are averages of other people's speech. This runs on yours — your
accent as whisper heard it, your vocabulary, your sentence lengths — because a
model that wins on a leaderboard and loses on your dictations is the wrong model.

Three numbers per candidate, and the second matters most:

  latency      how long you wait, per utterance
  rejected     how often the integrity guard threw the output away, meaning the
               model tried to reword you rather than tidy you. Every rejection is
               a fallback to the raw transcript, so a fast model that rejects
               often is slower AND worse in practice than its timings suggest.
  changed      how often it did anything at all — a model that returns the input
               untouched is fast because it is doing nothing

Read-only: reads the history database, writes nothing, pastes nothing.

Usage:
    ./.venv/bin/python tools/cleanup_bench.py
    ./.venv/bin/python tools/cleanup_bench.py --models qwen2.5:3b-instruct,qwen3:4b
    ./.venv/bin/python tools/cleanup_bench.py --limit 30
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import polish, store  # noqa: E402


# The prompt tells the model hedges are content and must survive verbatim. A
# model that strips them is worse at this job however fast it is, and the
# structural guard cannot see it: deleting "basically" is a legal deletion-only
# edit. So it is measured here instead. Multi-word hedges are checked as phrases.
_HEDGES = (
    "i think", "basically", "kind of", "sort of", "maybe", "probably",
    "i guess", "honestly", "actually", "to be fair",
)


def _hedges_lost(raw: str, out: str) -> int:
    """Hedges present in the transcript and missing from the cleanup."""
    r, o = raw.lower(), out.lower()
    return sum(1 for h in _HEDGES if r.count(h) > o.count(h))


def _fillers_left(out: str) -> int:
    """Filler words the cleanup was supposed to remove and did not."""
    return sum(1 for w in polish._tokens(out) if w in polish._FILLERS)


def _sample(limit: int) -> list[str]:
    """Real transcripts that actually exercise the cleanup pass.

    Deliberately only utterances where cleanup has something to do. Including the
    ones it skips would dilute every average with zeros and make each model look
    identical — the skip is a property of the transcript, not of the model.
    """
    rows = store.history_all()
    usable = [r["raw_text"] for r in rows if r["raw_text"] and polish.needs_cleanup(r["raw_text"])]
    # Longest first: length drives latency, so a short sample should be the hard
    # cases rather than a random mix that flatters whichever model got the short ones.
    usable.sort(key=len, reverse=True)
    return usable[:limit]


def _warm(model: str) -> bool:
    """Load the model before timing anything. A cold first call costs seconds and
    would be charged to whichever model happened to be measured first."""
    original = polish.MODEL
    polish.MODEL = model
    try:
        polish.polish("um hello there")
        return True
    except Exception as e:
        print(f"  skipped — {type(e).__name__}: {str(e)[:70]}")
        return False
    finally:
        polish.MODEL = original


def bench(model: str, samples: list[str]) -> dict | None:
    """Measure one model on the given transcripts. Same transcripts for every model.

    Four things are counted, and the second is the one that decides between two
    models of similar speed:

      latency      what the user waits, per utterance (not per model call —
                   polish() makes one call per sentence needing cleanup)
      wasted       calls whose answer the integrity guard refused. The user paid
                   for those and received the raw transcript. The previous
                   version of this tool reported "unchanged", which merged a
                   refused answer with a model that correctly changed nothing —
                   opposite meanings, same number.
      hedges lost  content the prompt says to keep, deleted anyway. A legal
                   deletion-only edit, so the guard cannot catch it.
      fillers left what it was asked to remove and did not.
    """
    if not _warm(model):
        return None
    original = polish.MODEL
    real_guard = polish._is_rewrite
    polish.MODEL = model

    calls = 0
    refused = 0

    def counting_guard(raw: str, out: str) -> bool:
        nonlocal calls, refused
        calls += 1
        verdict = real_guard(raw, out)
        refused += bool(verdict)
        return verdict

    polish._is_rewrite = counting_guard  # type: ignore[assignment]
    latencies, changed, hedges_lost, fillers_left = [], 0, 0, 0
    try:
        for text in samples:
            t0 = time.perf_counter()
            out = polish.polish(text)
            latencies.append((time.perf_counter() - t0) * 1000)
            if out != text:
                changed += 1
            hedges_lost += _hedges_lost(text, out)
            fillers_left += _fillers_left(out)
    finally:
        polish.MODEL = original
        polish._is_rewrite = real_guard  # type: ignore[assignment]
    n = len(latencies)
    return {
        "model": model,
        "utterances": n,
        "median_ms": statistics.median(latencies),
        "p90_ms": sorted(latencies)[int(n * 0.9) - 1] if n else 0.0,
        # standard.md: watch the worst case, not the mean. An average of 600ms
        # hides the one that took four seconds and reached a user.
        "worst_ms": max(latencies) if latencies else 0.0,
        "model_calls": calls,
        "calls_per_utterance": round(calls / n, 2) if n else 0.0,
        "wasted_calls": refused,
        "wasted_pct": round(100 * refused / calls, 1) if calls else 0.0,
        "changed_pct": 100 * changed / n if n else 0.0,
        "hedges_lost": hedges_lost,
        "fillers_left": fillers_left,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--models",
        default="qwen2.5:3b-instruct",
        help="comma-separated Ollama model tags to compare",
    )
    ap.add_argument("--limit", type=int, default=25, help="utterances per model")
    ap.add_argument("--json", type=Path, help="write the full result set here")
    args = ap.parse_args()

    samples = _sample(args.limit)
    if not samples:
        print("No dictations in your history need cleanup — nothing to measure.")
        return 1
    words = [len(s.split()) for s in samples]
    print(f"{len(samples)} real utterances, {min(words)}–{max(words)} words "
          f"(median {statistics.median(words):.0f})\n")

    results = []
    for model in [m.strip() for m in args.models.split(",") if m.strip()]:
        print(f"{model} …", flush=True)
        r = bench(model, samples)
        if r:
            results.append(r)
            print(f"  median {r['median_ms']:.0f}ms   p90 {r['p90_ms']:.0f}ms   "
                  f"changed {r['changed_pct']:.0f}%")

    if not results:
        print("\nNothing ran. Is Ollama running, and are those models pulled?")
        return 1

    head = (f"\n{'model':<24}{'median':>9}{'p90':>8}{'worst':>8}{'calls/utt':>11}"
            f"{'wasted':>8}{'changed':>9}{'hedges lost':>13}{'fillers left':>14}")
    print(head)
    print("-" * len(head))
    for r in sorted(results, key=lambda x: x["median_ms"]):
        print(f"{r['model']:<24}{r['median_ms']:>8.0f}ms{r['p90_ms']:>7.0f}ms"
              f"{r['worst_ms']:>7.0f}ms{r['calls_per_utterance']:>11.2f}"
              f"{r['wasted_pct']:>7.0f}%{r['changed_pct']:>8.0f}%"
              f"{r['hedges_lost']:>13}{r['fillers_left']:>14}")

    if len(results) > 1:
        best, worst = min(results, key=lambda r: r["median_ms"]), max(results, key=lambda r: r["median_ms"])
        print(f"\n{best['model']} is {worst['median_ms'] / best['median_ms']:.1f}x "
              f"faster than {worst['model']}.")
    if args.json:
        args.json.write_text(json.dumps(
            {"utterances": len(samples), "results": results}, indent=2
        ))
        print(f"\nwrote {args.json}")
    print("\n'changed' is not a score on its own: a model that changes nothing is "
          "fast because it does nothing,\nand one that changes everything may be "
          "rewriting you — which the integrity guard then refuses.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
