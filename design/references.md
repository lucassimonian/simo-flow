# Reference apps for SimoFlow 3

Every design choice for SimoFlow 3 must trace to a line in this file.
If a choice cannot point at a screenshot below, it does not ship.

Captured 28 November 2026. Images live in `design/references/<app>/`.
Colour values marked **measured** were read from the pixels of the named
screenshot. Values marked **from source** were read from Handy's code.

The four surfaces: **pill** (the small floating window while you speak),
**menu bar** (icon and its menu), **settings** (the settings window),
**icon** (app icon, not designed yet).

---

## 1. Handy

What it is: the open source app SimoFlow 3 is being rebuilt on (MIT).

| File | What it shows | Source |
|---|---|---|
| `handy/overlay-pill-from-source.jpg` | The current pill, recording and working | Rendered from Handy's own CSS and markup, unchanged: [`src/overlay/RecordingOverlay.css`](https://github.com/cjpais/Handy/blob/main/src/overlay/RecordingOverlay.css), [`RecordingOverlay.tsx`](https://github.com/cjpais/Handy/blob/main/src/overlay/RecordingOverlay.tsx) lines 284-337 (local copy `~/Lucas/Reference/handy/src/overlay/`) |
| `handy/demo-video-settings.jpg` | An early settings window, dark | Frame at about 0:26 of [handy.computer/handy-video.mp4](https://handy.computer/handy-video.mp4) (old version; the current one is grouped, see source below) |
| `handy/site-hero.jpg` | The public site | [handy.computer](https://handy.computer) |
| `handy/tray-idle.png`, `tray-recording.png`, `tray-transcribing.png` | The three menu bar icons, one per state (white, for a dark menu bar) | [`src-tauri/resources/`](https://github.com/cjpais/Handy/tree/main/src-tauri/resources) |

### Pill
TAKE
- **Size and shape:** 40px tall, 24px corner radius, 172px wide at rest,
  216px while working (`RecordingOverlay.css`, `--ov-base-h`, `--ov-rest-w`,
  `--ov-work-w`; seen in `overlay-pill-from-source.jpg`).
- **Layout:** three slots, status dot left, waveform centre, cancel or timer
  right. The centre stays centred in every state (`.sbase` grid).
- **Waveform bars:** 9 bars, 4px wide, 3px apart, 2px rounded ends, 3 to 18px
  tall (`.swave i`).
- **Flat surface:** a 1px hairline border, no drop shadow, no blur
  (`.scard` comment: "Flat: no drop shadow").
- **Motion:** pop in over 460ms with the ease `cubic-bezier(0.22, 1, 0.36, 1)`;
  width change between states uses the same 460ms ease.
- **Honest "getting ready" state:** grey bars that pulse until the microphone
  actually delivers sound (`.swave.arming`). The pill never pretends to listen.
- **Wording:** "Transcribing..." while working.

LEAVE
- **Pink** (`#faa2ca` light, `#f28cbb` dark, theme.css). It is Handy's brand;
  SimoFlow on pink would read as a Handy reskin.
- The live-text panel that grows to 392px. Out of scope for the first build.

### Menu bar
TAKE
- **Three icon states:** idle, recording, transcribing, each its own image
  (`tray-idle.png`, `tray-recording.png`, `tray-transcribing.png`).
- **A native Mac menu,** not a web panel (`src-tauri/src/tray.rs` builds it
  with `Menu`, `MenuItem`, `Submenu`).
- **Items:** Settings, Check for updates, Copy last transcript, Cancel
  (only while recording), the active model as a submenu, Quit (`tray.rs`
  lines 669-730).

LEAVE
- The language submenu. SimoFlow is English-only today.

### Settings
TAKE
- **Grouped rows:** a small grey uppercase group title, then one bordered
  rounded box with thin lines between rows
  ([`src/components/ui/SettingsGroup.tsx`](https://github.com/cjpais/Handy/blob/main/src/components/ui/SettingsGroup.tsx) lines 15-27).
- **Row:** title 14px medium, a one-line description under it, the control on
  the right (`demo-video-settings.jpg`: "Push To Talk / Hold to record, release
  to stop").
- **Shortcut shown as a key chip with a reset arrow beside it**
  (`demo-video-settings.jpg`, "option + space" chip).
- **Warm dark ground** `#2c2b29` and near-white text `#fbfbfb` (theme.css).
- **Status colours:** green `#2f7d5b` / `#86c9a4` for "done", amber
  `#d97706` for warning, red `#dc2626` for error (theme.css, "Pink already
  means recording, so it gets its own hue").

LEAVE
- The bubble wordmark and hand mascot (`site-hero.jpg`). They are Handy's
  identity; SimoFlow keeps the engine, not the face.
- The cream website ground. That is the marketing site, not the app.

---

## 2. Wispr Flow

**Clean-room only.** Every image is from the public website. Nothing was
downloaded from the app, and the app was not opened or inspected.
The help centre pages (docs.wisprflow.ai) carry no screenshots, so there is
**no public image of Wispr's settings window** and no Wispr choice for
settings appears anywhere.

| File | What it shows | Source |
|---|---|---|
| `wispr-flow/hero-flow-bar.jpg` | The Flow bar drawn on the homepage, light ground | [wisprflow.ai](https://wisprflow.ai), first screen |
| `wispr-flow/flow-bar-over-video.jpg` | The Flow bar over a moving photo | [wisprflow.ai](https://wisprflow.ai), "4x faster than typing" section |
| `wispr-flow/cleaning-up-pill.jpg` | The working state, "Cleaning up..." | [wisprflow.ai](https://wisprflow.ai), "Flow edits as you speak" section |
| `wispr-flow/site-hero.jpg` | The full homepage first screen | [wisprflow.ai](https://wisprflow.ai) |

### Pill
TAKE
- **Near-black fill** `#1a1a1a` (measured, `flow-bar-over-video.jpg`).
- **A light outline ring** around the black capsule, so it shows on any
  background, dark or light (`flow-bar-over-video.jpg`, `hero-flow-bar.jpg`).
- **Nothing but the waveform** while you speak: no dot, no text, no timer.
  About 12 thin white bars, tallest in the middle (`flow-bar-over-video.jpg`).
- **Compact:** the bar is about 100 x 50px on the page, smaller than Handy's.
- **Working state is a different capsule with words:** "Cleaning up..." with
  a warm gradient rim (`cleaning-up-pill.jpg`).

LEAVE
- The serif headline type and cream `#ffffeb` page ground (`site-hero.jpg`).
  That is marketing, not the app.
- The lilac call-to-action `#f0d7ff` (measured, `site-hero.jpg`). Marketing.
- The curving text ribbons. A website animation, not product UI.

### Menu bar, settings
No public screenshots found. Nothing taken.

---

## 3. Superwhisper

| File | What it shows | Source |
|---|---|---|
| `superwhisper/recording-window.jpg` | The "Classic" recording window | [superwhisper.com/docs/get-started/quickstart](https://superwhisper.com/docs/get-started/quickstart) |
| `superwhisper/settings-configuration.jpg` | Settings: theme, recording window style, shortcuts | [superwhisper.com/docs/get-started/essential-settings](https://superwhisper.com/docs/get-started/essential-settings) |
| `superwhisper/settings-sound.jpg` | Settings: sound | same page |
| `superwhisper/settings-application.jpg` | Settings: application | [superwhisper.com/docs/get-started/settings-advanced](https://superwhisper.com/docs/get-started/settings-advanced) |
| `superwhisper/menu-bar-menu.jpg` | The menu bar menu | [superwhisper.com/docs/get-started/interface-menu-bar](https://superwhisper.com/docs/get-started/interface-menu-bar) |

### Pill
TAKE
- **Shortcut hints printed on the window:** "Stop ⌥ Space", "Cancel esc", each
  key in a small grey key chip (`recording-window.jpg`).
- **Grey waveform, brighter in the middle:** dim bars `#9d9d9d` (measured),
  the loudest ones near white. Colour is not used to say "recording".
- **Dark graphite body** `#303130` with a darker footer strip `#262726`
  (measured, `recording-window.jpg`).

LEAVE
- The size. The Classic window is about 430 x 120pt, much bigger than a pill.
  SimoFlow's pill stays small (Handy and Wispr both prove the small form).

### Menu bar
TAKE
- **Item order and wording** (`menu-bar-menu.jpg`): "Toggle Recording",
  "History...", "Settings... ⌘,", separator, the microphone as a submenu
  ("MacBook Pro Microphone >"), the model as a submenu, separator,
  "Version 2.18.3" greyed, "Check for Updates...", "Quit ⌘Q".
- **The microphone in the menu,** so switching mics never needs the
  settings window.

LEAVE
- "Transcribe File...". SimoFlow does not transcribe files.

### Settings
TAKE
- **Sidebar of sections with small coloured square icons** (Home, Modes,
  Vocabulary, Configuration, Sound, Models library) on a sidebar `#3c3d3c`
  next to a content area `#2d2e2d` (measured, `settings-configuration.jpg`).
- **Rounded group cards** `#3d3e3d` on the darker content area, rows divided
  by thin lines (measured, `settings-configuration.jpg`).
- **Row:** title, grey subtitle under it ("Hold to record, release when
  done"), control on the right.
- **Key chips for shortcuts** (`⌥`, `Space`, `Fn`) with a reset arrow
  (`settings-configuration.jpg`).
- **Picture choices:** the recording window style is chosen by clicking a
  small picture of it, Classic / Mini / None, blue ring on the chosen one
  (`settings-configuration.jpg`).

LEAVE
- The "PRO" badge and anything about plans. SimoFlow is free and local.
- "Meetings" and "Modes". Not SimoFlow features.

---

## 4. macOS (built-in Dictation and Apple's own menu bar guidance)

| File | What it shows | Source |
|---|---|---|
| `macos/dictation-cursor-capsule-macos14.jpg` | Dictation on macOS 14: a small orange capsule under the text cursor | [Apple guide, macOS 14](https://support.apple.com/guide/mac-help/use-dictation-mh40584/14.0/mac/14.0) |
| `macos/dictation-feedback-window-macos12.jpg` | Dictation on macOS 12: the older feedback window with a "Done" button | [Apple guide, macOS 12](https://support.apple.com/guide/mac-help/use-dictation-mh40584/12.0/mac/12.0) |
| `macos/hig-menu-bar-extra.jpg` | Apple's own example of a menu bar icon and its menu | [Apple HIG, The menu bar](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar) |

Note: Apple's current guide (macOS 27) has no picture. The macOS 14 picture
is the newest public one. The wording of the current guide still says a
microphone icon appears by the cursor.

### Pill
TAKE
- **A single strong colour means "listening":** amber `#febb2a` (measured,
  `dictation-cursor-capsule-macos14.jpg`).
- **Microphone glyph plus a short label in one capsule,** divided by a thin
  line (mic glyph | "EN US").
- **Tiny:** about 80 x 28pt. The smallest pill of all the references.

LEAVE
- **Sitting at the text cursor.** SimoFlow pastes into any app, and many apps
  do not report where the cursor is; a pill that jumps around is worse than
  one in a fixed place.
- The macOS 12 floating "Done" window. Apple itself replaced it.

### Menu bar
TAKE
- **Monochrome icon in a rounded highlight when its menu is open**
  (`hig-menu-bar-extra.jpg`).
- **Short menu, icons optional, one separator before the settings item,**
  wording like "Open Keyboard Settings" (`hig-menu-bar-extra.jpg`).
- **System menu material and type** (San Francisco, 13pt). Draw nothing
  custom inside the menu.

### Settings
No Apple settings screenshot was captured. Apple's System Settings pattern
reaches SimoFlow through Superwhisper, whose settings window follows it
(sidebar, grouped cards, rows with controls on the right).

---

## What was not captured, and why

1. **Wispr Flow settings window and menu.** Its help centre has no
   screenshots, and the terms forbid looking inside the app.
2. **Handy's current settings window as an image.** Handy's UI only renders
   inside its app. The structure comes from its source code instead
   (`SettingsGroup.tsx`), and the only picture is an older version from its
   demo video.
3. **macOS System Settings.** No public Apple image found in one search;
   not captured from this Mac's screen, because a screen capture needs
   Lucas's say-so first.
