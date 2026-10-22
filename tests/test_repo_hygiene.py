"""Nothing private may be tracked by git. This is a public repository.

On 2026-10-22 a `git add -A` committed seven real voice recordings — 6.8MB of
the author speaking — because `.gitignore` said `tests/*.wav`, which does not
match `tests/cases/*.wav` one directory deeper. Nothing had been pushed, so the
blobs were purged from history before any of it left the machine. It was caught
by a manual audit, which is exactly the kind of check that does not happen the
next time.

So it is a test. A recording of someone's voice reaching a public repo is not a
latency regression or a style nit; it is the one failure in this project that
cannot be undone by a later commit, because a clone keeps whatever it was given.

Run: ./.venv/bin/python -m pytest tests/test_repo_hygiene.py -q
"""
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Media carries a person. Audio is the author's voice, images and video can be
# a screen holding anything. The repo does ship documentation screenshots, so
# those are listed explicitly below rather than the whole extension being
# allowed — an unexpected new .png is a thing to look at, not to wave through.
PRIVATE_SUFFIXES = {
    ".wav", ".aiff", ".aif", ".m4a", ".mp3", ".flac", ".caf", ".ogg", ".opus",
    ".mov", ".mp4", ".avi",
}

# Data that is private by nature: the dictation history, the log, model weights,
# and anything a tool wrote out as results.
PRIVATE_NAMES = {".db", ".sqlite", ".sqlite3", ".log", ".bin", ".gguf", ".pt", ".onnx"}

# Documentation assets that are deliberately published. Each one is a decision,
# so each one is written down. Adding a file here is the moment to ask whether
# it shows anything it should not.
ALLOWED_MEDIA = {
    "docs/dashboard-home.png",
    "docs/dashboard-home-dark.png",
    "docs/dashboard-insights.png",
    "docs/dashboard-privacy.png",
    "docs/demo.gif",
}


def _tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    if out.returncode != 0:
        pytest.skip("not a git checkout")
    return [line for line in out.stdout.splitlines() if line]


def test_no_voice_or_private_data_is_tracked() -> None:
    """No audio, video, database, log, model or results file may be in the repo."""
    tracked = _tracked_files()
    assert tracked, "git ls-files returned nothing — the check would pass vacuously"

    offenders = []
    for path in tracked:
        if path in ALLOWED_MEDIA:
            continue
        suffix = Path(path).suffix.lower()
        if suffix in PRIVATE_SUFFIXES or suffix in PRIVATE_NAMES:
            offenders.append(path)
        elif path.endswith("-results.json") or path.endswith("_results.json"):
            offenders.append(path)

    assert not offenders, (
        "these are tracked by git and this repository is public:\n  "
        + "\n  ".join(offenders)
        + "\n\nIf it is a recording, a log or a database it must never be committed: "
        "add it to .gitignore, `git rm --cached` it, and purge it from history "
        "before pushing. If it is a documentation asset, add it to ALLOWED_MEDIA "
        "in this test, having checked what it shows."
    )


def test_gitignore_covers_nested_audio() -> None:
    """The rule that failed: a pattern matching one directory level only.

    `tests/*.wav` passed every review and still let `tests/cases/*.wav` through.
    This asserts git itself ignores a nested path, rather than asserting the text
    of the pattern — the pattern is not the contract, the behaviour is.
    """
    probe = "tests/some/new/subdir/recording.wav"
    out = subprocess.run(
        ["git", "check-ignore", "-q", probe], cwd=ROOT, capture_output=True, check=False
    )
    assert out.returncode == 0, (
        f"git would NOT ignore {probe}. A recursive pattern such as tests/**/*.wav "
        "is required: a single-level pattern is what let seven voice recordings "
        "into a commit on 2026-10-22."
    )


if __name__ == "__main__":
    test_no_voice_or_private_data_is_tracked()
    test_gitignore_covers_nested_audio()
    print("repo hygiene OK — nothing private is tracked, nested audio is ignored")
