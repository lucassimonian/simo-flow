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

# Scripts, not topics: Lucas asked for something he can simply read, and a case
# set that gets recorded beats a better one that does not. The cost is that read
# speech pauses more tidily than spontaneous speech, which flatters a
# pause-splitter — so the hesitations, restarts and filler are written into the
# text. Square brackets are directions to the reader and are never read aloud.
SCRIPTS = [
    ("warm-up", """
Simo Flow is a dictation app that runs entirely on my own Mac. I hold down the
function key, I talk, I let go, and the words I said appear wherever my cursor
happens to be. Nothing I say leaves this machine. I built it because the app I
was paying for kept cutting me off part way through a long sentence, and I
wanted to find out whether I could do better myself.
"""),
    ("technical terms", """
The slow part is not the microphone and it is not the paste. It is the
transcription. Whisper works through my recording in thirty second blocks, one
after another, so a sixty second recording costs twice what a thirty second one
costs. The median wait is about one second, which is fine, but on anything over
fifteen seconds it is two point one seconds, and the worst case I have measured
is twenty six point seven seconds. Forty seven per cent of what I dictate is
over fifteen seconds long.
"""),
    ("read this one fast", """
[Read this as fast as you comfortably can, without stopping.]
Right, so what I actually want is a thing that reads every job board for me
overnight, scores each role out of ten against what I am good at, throws away
anything under a seven, drafts a cover letter for the ones that survive, and
then just hands me a list in the morning with the three best ones at the top so
I can say yes or no and get on with my day.
"""),
    ("hesitant, with restarts", """
[Read every hesitation exactly as written, including the ums.]
So I was going to say that I should open source all of it, because, um, because
the whole point is that someone can see the work. But actually, no, hang on, let
me start that again. The point isn't the quantity. Um. It's that one person
opening one repository can tell within about thirty seconds whether I know what
I'm doing. So, I don't know, maybe three good ones. Yeah. Three good ones and
nothing else.
"""),
    ("numbers and names", """
There are one thousand two hundred and thirty five dictations in the database.
The median wait is one point zero seconds. On speech over fifteen seconds the
median is two point one seconds and the worst case is twenty six point seven.
The longest single recording is one hundred and seventy six point nine seconds.
About four per cent of the time the microphone refuses to open, but in an
isolated test of two hundred attempts it failed zero times. Sixty four guards
out of sixty four are proven by mutation testing.
"""),
    ("no pauses", """
[Try not to pause at all. One continuous run.]
The audit started as a quick look at the code and then it turned into four days
because every time I fixed one thing I found two more underneath it and the
worst one was a refactor that had quietly disconnected two of the safety checks
so the tests were still passing and still reporting everything green while
actually testing nothing at all which is exactly the kind of failure that hides
itself and that is why I now add a check in the same commit as the thing it is
checking.
"""),
    ("many pauses", """
[Pause properly at every full stop. Count to two in your head.]
There are four phases. Phase zero was the quality audit. That is finished and
merged. Phase one was reading the competition. That is finished too. Phase two
is measuring what chopping up the audio costs in accuracy. That is what this
recording is for. Phase three only happens if phase two says it is safe. Phase
four is the leftover quality work.
"""),
    ("the ugly one", """
[The important one. Read it all, including every correction.]
Hi, so, I'm reaching out because I saw the role and I think, um, I think I'd be
a good fit. My background is, well, it's not a traditional engineering
background, I came at this sideways. Sorry, let me put that better. I've spent
the last year building real things that people use, including a dictation app
that runs locally and a system that reads every job board and scores the roles
against what I'm actually good at. The thing I keep coming back to is, and this
is the bit I care about, I don't ship work I can't defend. Um. If that sounds
like the kind of person you need then I'd love to talk. Either way, thanks for
reading this far.
"""),
]


def record_one(label: str, script: str, idx: int, total: int, min_sec: float) -> np.ndarray | None:
    print(f"\n{'=' * 72}")
    print(f"  CASE {idx} OF {total} — {label}")
    print(f"{'=' * 72}")
    print(script.strip())
    print("\n  [Anything in square brackets is an instruction — do not read it aloud.]")
    print("  Press Enter, read it out loud, press Enter again. 's' skips this one.")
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
    for i, (label, script) in enumerate(SCRIPTS, 1):
        samples = record_one(label, script, i, len(SCRIPTS), args.min_sec)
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

    print(f"\n{kept} of {len(SCRIPTS)} recorded in {args.out}")
    print(f"next: ./.venv/bin/python tools/vad_eval.py --json vad-eval-results.json {args.out}/*.wav")
    return 0 if kept else 1


if __name__ == "__main__":
    sys.exit(main())
