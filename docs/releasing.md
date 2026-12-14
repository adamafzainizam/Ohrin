# Releasing

Ohrin uses Semantic Versioning. The version lives in `ohrin/__init__.py`, and `tests/test_version.py` checks that the newest heading in `CHANGELOG.md` matches it.

1. On a branch, set `__version__`, move the `[Unreleased]` entries in `CHANGELOG.md` under a new `## [X.Y.Z] - YYYY-MM-DD` heading, update the compare links at the bottom, and write `docs/releases/vX.Y.Z.md`. Merge it once CI is green.
2. Tag the merge commit on `main` and push the tag:

       git tag -a vX.Y.Z -m "Ohrin X.Y.Z"
       git push origin vX.Y.Z

   The tag starts the "Build desktop app" workflow, which tests, builds and self-tests the app on Linux, Windows and macOS.
3. When all three jobs pass, the release job creates a draft release for the tag (or reuses it), with `docs/releases/vX.Y.Z.md` as its notes, and attaches `Ohrin-X.Y.Z-linux-x64.tar.gz`, `Ohrin-X.Y.Z-windows-x64.zip` and `Ohrin-X.Y.Z-macos-arm64.zip`. Nothing needs to be downloaded or uploaded by hand.
4. Check the draft: three assets, their sizes, and their digests against the `sha256sum` lines in the release job log. Then publish it by hand.

Only the release job, on tag pushes, has `contents: write`, and it never publishes. A reused draft keeps its title and notes, so delete the draft first if the notes changed. Re-running a failed tag run is safe while the release is a draft; it refuses to touch a published release.

The app downloads `openmic-mlp.pt` from the v0.1.0 release. Do not delete that release or that file, or new installs cannot get the model.
