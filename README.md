# SimoFlow

**Local, offline voice dictation for macOS.** Press a shortcut, speak, and your
words are typed into whatever app you are using. Your voice never leaves your Mac.

- **Offline only.** Speech is transcribed on your Mac. Optional clean-up runs on
  Apple Intelligence or a local model through Ollama (`http://localhost:11434/v1`).
  There are no cloud providers, and a settings file that names one falls back to
  the local provider when it loads.
- **No auto-updater.** SimoFlow never checks the internet for new versions.
- **macOS first.** CI and releases target macOS.

The previous Python version is preserved at the tag
[`python-final`](https://github.com/lucassimonian/simo-flow/tree/python-final).

## Build from source

You need [Rust](https://rustup.rs/) (stable) and [Bun](https://bun.sh/).

```bash
bun install
bun run tauri dev                      # run in development
bun run tauri build --bundles app      # build SimoFlow.app
```

The app lands in `src-tauri/target/release/bundle/macos/SimoFlow.app`.
[BUILD.md](BUILD.md) has more detail.

## Checks

```bash
.claude/skills/verify-changes/check.sh
```

Runs the same four checks as CI: `cargo test`, `cargo clippy`, `bun run lint`
and `bun run build`.

## Where your data lives

`~/Library/Application Support/com.lucassimonian.simoflow/`: settings, history
and downloaded models. Nothing is sent anywhere.

## Shortcuts stop working (Secure Input)

While macOS Secure Input is on, no app can see your key presses, so the
dictation shortcut does nothing. SimoFlow shows a banner when this happens.
Secure Input is turned on by a focused password field, by Terminal's
**Secure Keyboard Entry** menu item, and sometimes stays stuck after the login
screen. Close the password prompt or turn off Secure Keyboard Entry; if it
stays stuck, log out and back in.

## License

MIT. See [LICENSE](LICENSE). Third-party notices are in
[ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md), which also ships inside the app.
