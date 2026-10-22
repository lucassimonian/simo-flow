#!/usr/bin/env python3
"""Record long spoken cases for the VAD eval, at the format whisper wants.

SimoFlow keeps transcripts and discards audio, so a long-utterance eval set
cannot be recovered from ~/.simo-flow.db. This records one, in the speaker's
own voice and vocabulary, which is the only kind of case a reviewer trusts.

No script to read: the grader compares segmented against whole-utterance
transcription of the same audio, so there is no reference text to match.
Natural speech — hesitations, restarts, filler — is the harder and more
representative input.

Usage:
    ./.venv/bin/python tools/record_cases.py
    ./.venv/bin/python tools/record_cases.py --out tests/cases --min-sec 20
"""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd

RATE = 16000  # matches engine.audio.RATE; whisper resamples anything else anyway

PROMPTS = [
    ("warm-up, plain",
     "Describe what SimoFlow does and why you built it, as if to a friend who does not code."),
    ("technical terms",
     "Explain the 26.7 second problem: what happens between releasing the key and the text "
     "appearing, and which part is slow."),
    ("fast and excited",
     "Talk, as fast as you comfortably can, about what you want the career agent to do for you."),
    ("hesitant, restarts",
     "Think out loud about whether to open-source more of your work — change your mind at least "
     "once, and start sentences over."),
    ("numbers and names",
     "Read out your measured numbers from memory: dictations, median wait, worst case, the share "
     "over fifteen seconds — and say which worries you most."),
    ("long, no pauses",
     "Tell the story of the quality audit in one breath-to-breath run, trying not to pause."),
    ("long, many pauses",
     "List the four phases of the SimoFlow plan, pausing properly between each one."),
    ("the ugly one",
     "Dictate a message to a recruiter about your background — mid-sentence corrections, "
     "thinking aloud, trailing off and picking it back up. Aim for over a minute."),
]


def record_one(label: str, prompt: str, idx: int, total: int, min_sec: float) -> np.ndarray | None:
    print(f"\n── case {idx}/{total} — {label} " + "─" * 30)
    print(f"   {prompt}")
    print(f"   aim for {min_sec:.0f}s or more. Enter to start, Enter again to stop. 's' skips.")
    if input("   > ").strip().lower() == "s":
        return None

    chunks: list[np.ndarray] = []
    with sd.InputStream(samplerate=RATE, channels=1, dtype="float32", blocksize=512,
                        callback=lambda ind, frames, t, status: chunks.append(ind.copy())):
        print("   ● recording — speak now, Enter when done")
        input()
    if not chunks:
        print("   nothing captured — microphone delivered no audio")
        return None
    return np.concatenate(chunks).reshape(-1)


def save(samples: np.ndarray, path: Path) -> None:
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("tests/cases"))
    ap.add_argument("--min-sec", type=float, default=20.0)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    print(f"input device: {sd.query_devices(kind='input')['name']}")
    print(f"writing to:   {args.out.resolve()}")

    kept = 0
    for i, (label, prompt) in enumerate(PROMPTS, 1):
        samples = record_one(label, prompt, i, len(PROMPTS), args.min_sec)
        if samples is None:
            continue
        dur = len(samples) / RATE
        peak = float(np.abs(samples).max())
        path = args.out / f"case{i:02d}-{label.replace(', ', '-').replace(' ', '-')}.wav"
        save(samples, path)
        kept += 1
        warn = ""
        if dur < args.min_sec:
            warn += f"  ⚠ under {args.min_sec:.0f}s — the long-utterance case needs length"
        if peak < 0.02:
            warn += "  ⚠ very quiet — check the input device"
        print(f"   saved {path.name}  {dur:.1f}s  peak {peak:.2f}{warn}")

    print(f"\n{kept} of {len(PROMPTS)} recorded in {args.out}")
    print(f"next: ./.venv/bin/python tools/vad_eval.py --json vad-eval-results.json {args.out}/*.wav")
    return 0 if kept else 1


if __name__ == "__main__":
    sys.exit(main())
