# What the field does, and what Simo Flow should take from it

**Date:** 2026-10-22 · **Method:** source read at a pinned commit, plus every
issue tracker. Each claim below carries a file-and-line pointer, a URL, or the
words *not published*. Nothing here is an estimate dressed as a measurement.

**Licence discipline.** VoiceInk is GPL-3, `themanyone/whisper_dictation` is
GPL-2-or-later, and Simo Flow is MIT. Their mechanisms are described in prose
with a pointer to where they live; **no line of their source is reproduced
here, and none was translated into this repo.** `whisper.cpp` and
`foges/whisper-dictation` are MIT, so quoting them carries no obligation.

**What was not measured.** Competitor latency. VoiceInk is a Swift app and
building it needs a full Xcode install, so no figure below is a stopwatch on
their code. Where a latency number exists it comes from their own issue
tracker, and is labelled *reported*. Simo Flow's own numbers are measured.

---

## The one engine fact that explains every design here

whisper.cpp does not transcribe "an utterance". It transcribes **fixed
30-second windows**, advancing one at a time (`WHISPER_CHUNK_SIZE 30` in
`include/whisper.h:36`; the advance in `src/whisper.cpp:7273`). Cost therefore
rises in steps, not smoothly: a 31-second recording costs two windows, a
61-second one costs three.

That single fact reframes the long-utterance problem. **The lever is not
"stream the audio" — it is "send fewer windows."** Silence occupies windows
exactly as speech does, and Simo Flow's own recordings are 47% over fifteen
seconds.

---

## The field, side by side

| | **Simo Flow** | **VoiceInk** (6.9k, GPL-3) | **themanyone** (294, GPL-2) | **foges** (221, MIT) |
|---|---|---|---|---|
| Engine | whisper.cpp server, separate process | whisper.cpp in-process, inside a Swift actor | whisper.cpp server, separate process or another machine | openai-whisper, in the recording thread |
| Model | large-v3-turbo q5_0 by default, base.en as the fast tier | none shipped; the user picks from a catalogue | `ggml-tiny.en` in the documented launch | `base` |
| Temperature | **0.0** | 0.2 | 0.2 | library default (*not published*) |
| Context between calls | n/a — one call | `no_context` on | none carried | n/a |
| Dictation vocabulary | user dictionary passed as the prompt | a fixed two-sentence greeting | none | none, open request since 2023 |
| Long speech | one batch at release | one batch at stop, no cap | **split on silence, pipelined** | one batch, **cut off at 30s** |
| Built-in VAD | **off** | **on by default**, bundled Silero | energy gate at −20 dB, not whisper's | off |
| Out-of-process | **yes, the engine** | no — the XPC service is for text refinement only | yes, the server | no |
| Insertion | clipboard + Cmd+V, clipboard restored | three methods, including direct Unicode typing | PyAutoGUI, evdev on Wayland | types one character at a time, inside a bare `except: pass` |

Pointers for the above: VoiceInk `LibWhisper.swift:36,38,63-68`,
`AppDefaults.swift:148`, `TranscriptionModelRegistry.swift:128-209`,
`WhisperPrompt.swift:15,51`, `CursorPaster.swift:217,228`,
`Shared/VoiceInkRefineXPCProtocol.swift:31-42`; themanyone
`record.py:103,110,116,126-130,221-226`, `whisper_cpp_client.py:66,413-419`,
`README.md:149,167-169`; foges `whisper-dictation.py:8,36,54-64,196-217,250`;
Simo Flow `engine/stt.py:24-27,124,212`, `engine/__main__.py:435`,
`engine/inject.py:1`.

---

## Verdicts

### Adopt

1. **Turn whisper's own VAD on, and measure what it costs.** The engine
   concatenates detected speech and inserts 100ms spacers, keeping a table that
   maps timestamps back (`src/whisper.cpp:6860-6884`). Because decode advances in
   30-second windows, deleting silence deletes whole windows. The installed
   `whisper-server` already accepts `--vad` with a Silero model; Simo Flow
   launches it without (`engine/stt.py:124`). **This is the cheapest available
   lever on the 26.7s case: one flag and a 2MB model, no pipeline rewrite.**
   VoiceInk ships it on by default (`AppDefaults.swift:148`), which is evidence it
   is safe in production but not evidence about accuracy — so it goes through
   `tools/vad_eval.py` like any other candidate.

2. **Keep a rolling pre-trigger buffer.** themanyone places a one-second delay
   line upstream of the recording gate (`record.py:103,110,223`), so opening the
   gate keeps the second *before* the key was pressed. VoiceInk's tracker shows
   why this matters, with their own log telemetry: about 1 second between hotkey
   and live capture, of which ~670ms is starting the audio unit
   ([#572](https://github.com/Beingpax/VoiceInk/issues/572)), and ~0.5s every time
   on Bluetooth ([#996](https://github.com/Beingpax/VoiceInk/issues/996)). Pure
   win: the audio already exists, it is only a question of keeping it.

3. **Record a typed reason for every discarded dictation.** VoiceInk
   distinguishes no-usable-microphone, audio-system-not-running and
   could-not-start (`Recorder.swift:33-36`) and rejects too-short captures locally
   (`CoreAudioRecorder.swift:226-236`). Simo Flow's ~4% mic-open failure is only
   diagnosable if each failure says *which* failure it was.

4. **Treat "same device" as insufficient grounds for reusing a prepared input.**
   VoiceInk's [#956](https://github.com/Beingpax/VoiceInk/issues/956) is the
   closest published match to Simo Flow's unexplained failures: zero-frame
   captures with the **device ID unchanged**, because the hardware's sample rate
   moved under an already-prepared audio unit. Their guard rebuilds when the device
   *or the capture format* changed (`CoreAudioRecorder.swift:123,146-148`). This is
   the first concrete suspect for the 4%, and it is a format check, not a device
   check.

5. **Consider migrating a live recording to a replacement device rather than
   failing it.** VoiceInk switches the input mid-recording with a pre-resolved
   fallback (`CoreAudioRecorder.swift:253-353`). If Continuity is taking the input
   device mid-session, this turns a lost dictation into a seam.

### Reject

6. **Streaming with word agreement.** VoiceInk's streaming path is not for local
   whisper at all — `supportsStreaming` is true only for their CoreML provider
   entries (`TranscriptionModelRegistry.swift:45-100`), and the machinery is
   substantial: re-transcribe every second from the last confirmed boundary,
   confirm a word only after three passes agree, require a five-word common
   prefix, then trim the buffer (`WordAgreementEngine.swift:33,41-47,107`). For a
   batch engine that is a large amount of new concurrency buying what VAD buys for
   one flag. Rejected for now, on cost rather than on principle.

7. **A recording cap.** foges force-stops at 30 seconds, which is also what
   triggers transcription (`whisper-dictation.py:215-217`), so long speech is
   silently truncated rather than split. Simo Flow has a 176.9-second real
   recording in its history. Rejected: this is the bug Simo Flow exists to not
   have.

8. **Raising temperature above zero.** Greedy decoding spends `best_of`
   decoders — default 5 — per window whenever temperature exceeds zero
   (`src/whisper.cpp:7241-7246,6187`), and the ladder starts from the configured
   value (`:7045-7053`). VoiceInk's 0.2 (`LibWhisper.swift:68`) therefore pays
   roughly five times the decode work per 30-second window from the first attempt,
   and the cost multiplies with duration. Simo Flow already sends 0.0
   (`engine/stt.py:212`). **Keep it.**

### Already done, and better

9. **The engine is out of process.** Simo Flow runs `whisper-server` as a
   separate process with the model resident (`engine/stt.py:95-133`). VoiceInk
   keeps whisper in-process in a Swift actor (`LibWhisper.swift:11`) — off the main
   thread, but a crash takes the app. Their XPC service covers text refinement
   only. foges decodes on the recording thread itself.

10. **A real dictation vocabulary.** Simo Flow passes the user's dictionary as
    the initial prompt (`engine/__main__.py:435`). VoiceInk passes a fixed
    greeting; foges has had the request open since 2023; themanyone sends no
    prompt at all.

11. **Failures are not swallowed.** foges wraps its keystroke loop in a bare
    `except: pass` (`whisper-dictation.py:250`), so a failed insertion is silent.
    Simo Flow's eighteen broad excepts each carry a stated reason, gated in CI.

---

## Where Simo Flow can be first

Nobody in this field publishes an accuracy-versus-segment-length measurement.
VoiceInk ships VAD on by default with no published evidence of what it costs in
words; themanyone splits on silence and joins the pieces by concatenation, with
no overlap stitching and no context carried
(`whisper_cpp_client.py:342-348,413-419`); neither small repo publishes a
latency figure at all, and neither publishes releases.

`tools/vad_eval.py` produces that number, with the decision rule fixed in
advance: **more than 2% word error against the whole-utterance transcript and
segmentation is rejected.** The wait is a nuisance; wrong words are a defect.

## Handy, on a microphone that stops answering (read 2026-11-06)

Read because of a real failure: on 5 Nov a mic close deadlocked inside CoreAudio
(`AudioOutputUnitStop` on our thread and PortAudio's `startStopCallback` on the
IO thread, each waiting on the other's lock) and every press after it captured
nothing. Handy is MIT (`cjpais/handy` at `82dfab9`, and its capture library
`handy-recorder` 0.1.0, also MIT), so ideas may be taken with credit.

- **Same default as ours.** Handy opens the mic per press and closes it after:
  `always_on_microphone` and `lazy_stream_close` both default to false
  (`src-tauri/src/settings.rs:588,1017,1049`). It does offer a 30-second
  keep-warm mode (`managers/audio.rs:21,682`), which cuts device start/stop
  cycles. Fewer cycles means fewer chances to hit a start/stop race.
- **Every device step has a deadline.** `handy-recorder`'s defaults:
  open 10s, close 5s, stop 5s, no audio 10s, stall 5s, with a watchdog ticking
  every 50ms (`src/capture/engine.rs:65-79`).
- **On a timeout it detaches, not restarts.** A close that misses its deadline
  leaves its thread behind ("the stream may stay open until the process exits",
  `engine.rs:489-503`). The next press opens a new recorder on a new thread.
  Faster than our restart, but only helps if a fresh stream on the same device
  is not caught by the same deadlocked lock. Not established either way.
- **A stream that ran but delivered nothing is a named failure** (`Stalled`,
  `NoAudio`, `src/error.rs:95,132,209`), and the app rebuilds it before the next
  press (`managers/audio.rs:800-840`).

**Taken:** the deadline idea. SimoFlow's watchdog (`engine/audio.py`,
`DEVICE_OP_LIMIT_SEC`) restarts the process instead of detaching, because the
deadlock we measured holds locks that a new stream may need. A restart is
slower (about 5s). Both halves seen on 6 Nov: launchd restarted a killed engine
unaided, and a fresh engine dictated normally. A real deadlock has not yet been
recovered this way. **Open:** whether the race comes from PortAudio
itself, which `cpal` would avoid. Worth measuring before changing audio library.

## Two notes on method, for anyone repeating this

- `gh search issues` returns nothing for both small repos while
  `gh issue list --state all` returns nine and ten. GitHub's search index does
  not cover low-star repositories, so a search-only sweep reports "no issues
  found" and quietly loses half the evidence.
- **Wispr Flow does not transcribe on the device.** Checked on an installed
  copy (v1.6.531) on 2026-10-22: the application ships no speech model and no
  inference library of any kind. It is a cloud product, so its speed on long
  speech is a datacentre result and is not comparable to anything that runs
  locally — a reviewer who treats the two as competitors on latency is comparing
  different categories. Further detail stays in working notes rather than here,
  per this repo's standing rule that competitor teardowns are not public
  documents.
