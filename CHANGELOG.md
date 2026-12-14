# Changelog

All notable changes to Ohrin are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). Before 1.0.0, a minor version may change the note schema or the app's behaviour.

## [Unreleased]

## [0.1.1] - 2026-12-15

### Changed

- The first-run setup now downloads the trained instrument head (from the v0.1.0 release, SHA-256 checked) along with the VGGish files, so a fresh install can show instrument candidates after one consented download.
- Tag builds attach the Linux, Windows and macOS archives to a draft GitHub release.

### Fixed

- Model downloads also trust the operating system's certificate bundle, so a packaged build can verify HTTPS on macOS and on Linux systems that keep certificates elsewhere than the build machine.

### Known limits

- The Windows and macOS builds pass the CI self-test, but their app windows have not been opened and checked by hand.
- The apps are unsigned, have no update check and do not bundle FFmpeg.
- Instrument candidates are experimental: expect missed instruments and false ones on full songs, and a voice can be reported on silence. The app now says so: on full songs, voice is shown as a weak hint without a score, and accuracy for guitar, bass and drums is marked as not established.

## [0.1.0] - 2026-12-14

First tagged release. Ohrin is still a local prototype: pulse, chord and instrument results are candidates, not facts.

### Added

- Workbench: load a local audio file, select a passage of up to three minutes, loop and slow it, with lanes for a track overview, time ruler, waveform, measured RMS level and per-instrument scores on one shared time axis. Zoom, pan and playhead follow by mouse, trackpad and keyboard.
- Inspector tabs for Measured, Pulse, Instruments, Guitar, Arrange and Notes. Findings go stale when the selection changes.
- Signal analysis through FFmpeg and NumPy: level, texture, pulse and chord candidates for the selected passage.
- Instrument candidates for guitar, bass, drums and voice from VGGish embeddings and a small head trained on OpenMIC-2018, shown as uncertain model output with a per-block timeline. See `docs/model-card.md` for held-out results and limits.
- In-session listening review marks, a seven-band listening EQ for playback, and passage note export as JSON (schema v3) without audio.
- System, light and dark themes with bundled Geist fonts and Phosphor icons.
- Desktop app: a PyInstaller build with a native window (pywebview), a browser fallback (`--browser`), single-instance handling, a headless `--self-test`, and a first-run setup panel that asks before any download and shows progress with a cancel button.
- Build workflow for Linux, Windows and macOS that runs the tests, builds the app and runs its self-test on each system.
- Experiments for training and checking the instrument head: OpenMIC training, VGGish validation, pooling, masking-curve and head-fix studies.
- The app reports its version in its log and in the self-test report.

### Security

- The local server listens on 127.0.0.1 only, rejects requests for other hosts, and refuses cross-origin POSTs and cross-site API GETs.
- Model downloads are size-limited, checked against recorded SHA-256 values and written atomically.
- PyTorch floor raised to 2.13.0.

### Known limits

- The Windows and macOS builds pass the CI self-test, but their app windows have not been opened and checked by hand.
- This version does not download the trained instrument head, so a fresh install shows instrument candidates as unavailable.
- The apps are unsigned, have no update check and do not bundle FFmpeg.
- The instrument model's behaviour on full commercial mixes has not been measured.

[Unreleased]: https://github.com/adamafzainizam/Ohrin/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/adamafzainizam/Ohrin/releases/tag/v0.1.1
[0.1.0]: https://github.com/adamafzainizam/Ohrin/releases/tag/v0.1.0
