# Releasing

Ohrin uses Semantic Versioning. The version lives in `ohrin/__init__.py`, and `tests/test_version.py` checks that the newest heading in `CHANGELOG.md` matches it.

1. On a branch, set `__version__`, move the `[Unreleased]` entries in `CHANGELOG.md` under a new `## [X.Y.Z] - YYYY-MM-DD` heading, update the compare links at the bottom, and write `docs/releases/vX.Y.Z.md`. Merge it once CI is green.
2. Tag the merge commit on `main` and push the tag:

       git tag -a vX.Y.Z -m "Ohrin X.Y.Z"
       git push origin vX.Y.Z

   The tag starts the "Build desktop app" workflow, which tests, builds and self-tests the app on Linux, Windows and macOS.
3. When all three jobs pass, download their artifacts from that run and rename the archives to `Ohrin-X.Y.Z-linux-x64.tar.gz`, `Ohrin-X.Y.Z-windows-x64.zip` and `Ohrin-X.Y.Z-macos-arm64.zip`.
4. Create the GitHub release from the tag with `docs/releases/vX.Y.Z.md` as its notes and attach the three archives:

       gh release create vX.Y.Z --verify-tag --title "Ohrin X.Y.Z" --notes-file docs/releases/vX.Y.Z.md Ohrin-X.Y.Z-*

The build workflow stays read-only on purpose (see `tests/test_packaging.py`), so it never creates or edits a release by itself.
