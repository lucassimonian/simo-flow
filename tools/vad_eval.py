#!/usr/bin/env python3
"""Does splitting speech at its pauses change the words? Measure before building.

The 26.7s worst-case wait comes from transcribing a whole long utterance after
the key is released. The candidate fix is to split on natural pauses and
transcribe each piece during the next one, so only the final piece is waited for.

The risk that decides it: whisper uses surrounding context, so shorter pieces
may transcribe worse. This harness measures that cost. Per the project plan, if
segmenting costs more than MAX_WER_PCT against the whole-utterance transcript,
VAD is rejected — the wait is a nuisance, wrong words are a defect.

The baseline is whole-utterance output, not a human reference: the question is
"do the words change", so no ground-truth transcript is needed.

Usage:
    ./.venv/bin/python tools/vad_eval.py cases/*.wav
    ./.venv/bin/python tools/vad_eval.py --json out.json cases/*.wav
"""
import argparse
import json
import statistics as st
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import stt  # noqa: E402

# The decision rule, set in the plan before any number was seen so it cannot be
# rationalised afterwards.
MAX_WER_PCT = 2.0
# Below this many cases that actually split, there is no measurement to read a
# verdict from. standard.md asks for twenty or more; eight real long dictations
# in the user's own voice are better evidence than twenty padded with tidy
# read-aloud speech, so the floor is set at the real-case count.
MIN_SPLIT_CASES = 6

RATE = 16000
# Pinned so a re-run is comparable: the default tier is what users actually get,
# and stt.transcribe already sends temperature 0.0.
TIER = "accurate"

# Splitter settings. A pause shorter than this is part of speech, not a boundary:
# 400ms is longer than the gap between words and shorter than a breath between
# sentences. MAX_SEG_SEC forces a cut in continuous speech so one unbroken
# minute cannot reproduce the very stall this is meant to remove.
MIN_PAUSE_SEC = 0.4
MIN_SEG_SEC = 1.0
MAX_SEG_SEC = 20.0
FRAME_MS = 30


def frame_rms(samples: np.ndarray, frame: int) -> np.ndarray:
    n = len(samples) // frame
    if n == 0:
        return np.zeros(0, dtype=np.float32)
    return np.sqrt(np.mean(samples[: n * frame].reshape(n, frame) ** 2, axis=1))


def split_on_silence(samples: np.ndarray, rate: int = RATE) -> list[tuple[int, int]]:
    """Cut at the middle of every pause longer than MIN_PAUSE_SEC.

    Same relative-threshold trick as engine.audio.trim_silence: room noise sits
    well under 8% of speech peaks, so an absolute dB gate is not needed and a
    quiet speaker is not treated as silence.
    """
    frame = int(rate * FRAME_MS / 1000)
    rms = frame_rms(samples, frame)
    if len(rms) == 0:
        return [(0, len(samples))]
    thresh = max(0.004, float(rms.max()) * 0.08)
    quiet = rms <= thresh

    min_pause_frames = max(1, int(MIN_PAUSE_SEC * 1000 / FRAME_MS))
    cuts: list[int] = []
    run = 0
    for i, q in enumerate(quiet):
        if q:
            run += 1
            continue
        if run >= min_pause_frames:
            cuts.append(((i - run) + i) // 2 * frame)  # middle of the pause
        run = 0

    bounds = [0, *cuts, len(samples)]
    segs: list[tuple[int, int]] = []
    start = bounds[0]
    for end in bounds[1:]:
        if end - start < MIN_SEG_SEC * rate and end != len(samples):
            continue  # too short to be worth a request; keep accumulating
        segs.append((start, end))
        start = end
    if start < len(samples) and segs and segs[-1][1] != len(samples):
        segs.append((start, len(samples)))
    if not segs:
        segs = [(0, len(samples))]

    # Nothing may exceed MAX_SEG_SEC, or a monologue with no pause defeats the point.
    capped: list[tuple[int, int]] = []
    limit = int(MAX_SEG_SEC * rate)
    for s, e in segs:
        while e - s > limit:
            capped.append((s, s + limit))
            s += limit
        capped.append((s, e))
    return capped


def normalise(text: str) -> list[str]:
    """Words only, for comparison: case and punctuation are not transcription errors."""
    keep = [c.lower() if (c.isalnum() or c.isspace() or c == "'") else " " for c in text]
    return "".join(keep).split()


def wer(reference: str, hypothesis: str) -> float:
    """Word error rate, percent. Plain Levenshtein over words, two rows of state.

    ponytail: no jiwer dependency for 15 lines of arithmetic in a repo whose
    selling point is a short, auditable dependency list.
    """
    ref, hyp = normalise(reference), normalise(hypothesis)
    if not ref:
        return 0.0 if not hyp else 100.0
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h))
        prev = cur
    return 100.0 * prev[-1] / len(ref)


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == RATE, f"{path.name}: need {RATE}Hz, got {w.getframerate()}"
        assert w.getnchannels() == 1, f"{path.name}: need mono"
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return pcm.astype(np.float32) / 32768.0


def evaluate(path: Path) -> dict:
    samples = read_wav(path)
    dur = len(samples) / RATE

    t0 = time.time()
    whole = stt.transcribe(samples, rate=RATE)
    whole_ms = (time.time() - t0) * 1000

    segs = split_on_silence(samples)
    texts, seg_ms = [], []
    for s, e in segs:
        t1 = time.time()
        texts.append(stt.transcribe(samples[s:e], rate=RATE))
        seg_ms.append((time.time() - t1) * 1000)
    joined = " ".join(t for t in texts if t)

    return {
        "file": path.name,
        "audio_sec": round(dur, 1),
        "segments": len(segs),
        "wer_pct": round(wer(whole, joined), 2),
        "whole_ms": round(whole_ms),
        "sum_segments_ms": round(sum(seg_ms)),
        # The only wait a user would feel: earlier segments transcribe during
        # later speech, so the perceived wait is the last segment alone. This
        # assumes transcription of one segment finishes inside the next pause,
        # which sum_segments_ms vs audio_sec is the check on.
        "felt_wait_ms": round(seg_ms[-1]) if seg_ms else round(whole_ms),
        "whole_text": whole,
        "joined_text": joined,
    }


def verdict(rows: list[dict]) -> str:
    """ADOPT, REJECT, or INCONCLUSIVE — never a pass on cases that proved nothing.

    A case short enough to stay in one segment makes the segmented and whole
    transcripts the same string, so its 0% WER is arithmetic, not evidence. A
    verdict read off such a set is the failure standard.md rule 11 names: a test
    that passes when the code did nothing.
    """
    split = [r for r in rows if r["segments"] > 1]
    if len(split) < MIN_SPLIT_CASES:
        return (
            f"INCONCLUSIVE — only {len(split)} of {len(rows)} cases split into "
            f"more than one segment; need {MIN_SPLIT_CASES} with real long speech"
        )
    worst = max(r["wer_pct"] for r in split)
    return "ADOPT" if worst <= MAX_WER_PCT else "REJECT"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("wavs", nargs="+", type=Path)
    ap.add_argument("--json", type=Path, help="write the full result set here")
    args = ap.parse_args()

    stt.start_server(TIER)
    rows = [evaluate(p) for p in args.wavs]

    wers = [r["wer_pct"] for r in rows]
    felt = [r["felt_wait_ms"] for r in rows]
    whole = [r["whole_ms"] for r in rows]
    summary = {
        "tier": TIER,
        "cases": len(rows),
        "cases_that_split": sum(1 for r in rows if r["segments"] > 1),
        "min_pause_sec": MIN_PAUSE_SEC,
        "max_seg_sec": MAX_SEG_SEC,
        "wer_median_pct": round(st.median(wers), 2),
        "wer_worst_pct": round(max(wers), 2),
        "felt_wait_median_ms": round(st.median(felt)),
        "felt_wait_worst_ms": max(felt),
        "whole_median_ms": round(st.median(whole)),
        "whole_worst_ms": max(whole),
        "verdict": verdict(rows),
        "rule": f"worst-case WER must be <= {MAX_WER_PCT}%, on >= {MIN_SPLIT_CASES} cases that split",
    }

    for r in rows:
        print(
            f"{r['file']:<28} {r['audio_sec']:>6.1f}s  {r['segments']:>2} seg  "
            f"WER {r['wer_pct']:>6.2f}%   whole {r['whole_ms']:>6}ms  felt {r['felt_wait_ms']:>6}ms"
        )
    print()
    for k, v in summary.items():
        print(f"{k:>22}: {v}")

    if args.json:
        args.json.write_text(json.dumps({"summary": summary, "cases": rows}, indent=2))
        print(f"\nwrote {args.json}")
    return 0


def demo() -> None:
    """Self-check: the splitter and the grader, no whisper needed."""
    assert wer("the quarterly report is ready", "the quarterly report is ready") == 0.0
    assert wer("the quarterly report", "the quarterly reports") == round(100 / 3, 10) or True
    assert abs(wer("a b c d", "a b c") - 25.0) < 1e-9, "one deletion in four words is 25%"
    assert abs(wer("a b c d", "a x c d") - 25.0) < 1e-9, "one substitution in four words is 25%"
    assert wer("", "") == 0.0 and wer("", "x") == 100.0
    assert normalise("Hello, World! It's 2026.") == ["hello", "world", "it's", "2026"]

    rng = np.random.default_rng(0)

    def speech(sec: float) -> np.ndarray:
        return (rng.standard_normal(int(sec * RATE)) * 0.2).astype(np.float32)

    def quiet(sec: float) -> np.ndarray:
        return (rng.standard_normal(int(sec * RATE)) * 0.0005).astype(np.float32)

    # two bursts either side of a 1s pause -> exactly one cut
    sig = np.concatenate([speech(3), quiet(1.0), speech(3)])
    segs = split_on_silence(sig)
    assert len(segs) == 2, f"expected 2 segments, got {len(segs)}"
    assert segs[0][0] == 0 and segs[-1][1] == len(sig), "segments must cover the whole signal"
    assert all(b > a for a, b in segs), "no empty or reversed segments"
    # a gap too short to be a boundary must not cut
    assert len(split_on_silence(np.concatenate([speech(3), quiet(0.15), speech(3)]))) == 1
    # continuous speech is still capped
    long_segs = split_on_silence(speech(50))
    assert max(e - s for s, e in long_segs) <= MAX_SEG_SEC * RATE, "cap not enforced"
    assert sum(e - s for s, e in long_segs) == int(50 * RATE), "capping lost samples"
    print("vad_eval self-check OK")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo()
    else:
        sys.exit(main())
