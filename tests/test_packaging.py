import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGING = ROOT / "packaging"


class PackagingTests(unittest.TestCase):
    def test_spec_bundles_web_and_uses_entry(self):
        spec = (PACKAGING / "ohrin.spec").read_text(encoding="utf-8")
        compile(spec, "ohrin.spec", "exec")
        self.assertIn("ohrin_entry.py", spec)
        self.assertRegex(spec, r'name="Ohrin"')
        self.assertRegex(spec, r'"web"')
        for excluded in ("experiments", "scripts", "tkinter"):
            self.assertIn(f'"{excluded}"', spec)
        for unused in ("requests", "urllib3", "certifi", "charset_normalizer", "idna", "pip_audit", "cachecontrol", "pip"):
            self.assertIn(f'"{unused}"', spec)
        self.assertIn("OHRIN_FREEZE_GTK", spec)
        self.assertIn("BUNDLE", spec)
        self.assertNotIn("icon=", spec)

    def test_entry_calls_app_main(self):
        entry = (PACKAGING / "ohrin_entry.py").read_text(encoding="utf-8")
        self.assertIn("from ohrin.app import main", entry)
        self.assertRegex(entry, r"sys\.exit\(main\(\)\)")
        compile(entry, "ohrin_entry.py", "exec")

    def test_gitignore_covers_build_outputs(self):
        for p in ("dist/x", "build/x", "foo.spec"):
            try:
                rc = subprocess.run(["git", "check-ignore", "-q", p], cwd=ROOT).returncode
            except OSError:
                self.skipTest("git not available")
            self.assertEqual(rc, 0, p)
        rc = subprocess.run(["git", "check-ignore", "-q", "packaging/ohrin.spec"], cwd=ROOT).returncode
        self.assertEqual(rc, 1, "the tracked spec must not be ignored")

    def test_requirements_desktop_pins_majors(self):
        lines = (ROOT / "requirements-desktop.txt").read_text(encoding="utf-8").splitlines()
        lines = [l.strip() for l in lines if l.strip() and not l.startswith("#")]
        self.assertIn("-r requirements-ml.txt", lines)
        for name, upper in (("pywebview", "<7"), ("pyinstaller", "<7")):
            match = [l for l in lines if l.lower().startswith(name)]
            self.assertEqual(len(match), 1, name)
            self.assertIn(upper, match[0])
            self.assertRegex(match[0], r">=\d")

    def _workflow(self):
        return (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")

    def _job(self, name):
        jobs = self._workflow().split("\njobs:\n", 1)[1]
        parts = re.split(r"(?m)^  ([A-Za-z][\w-]*):\s*$", jobs)
        return dict(zip(parts[1::2], parts[2::2]))[name]

    def test_workflow_default_permissions_are_read_only(self):
        text = self._workflow()
        self.assertRegex(text, r"(?m)^permissions:\n  contents: read\n\n")
        self.assertNotIn("pull_request_target", text)
        self.assertNotIn("secrets.", text)
        for job in ("build", "release"):
            block = self._job(job)
            self.assertEqual(block.count("actions/checkout@"), 1, job)
            self.assertIn("persist-credentials: false", block, job)

    def test_only_release_job_can_write(self):
        text = self._workflow()
        self.assertEqual(len(re.findall(r":\s*write\b|write-all", text)), 1)
        self.assertIn("contents: write", self._job("release"))
        self.assertNotIn("permissions:", self._job("build"))

    def test_release_job_runs_only_on_tag_push_after_all_builds(self):
        release = self._job("release")
        self.assertIn("needs: build", release)
        self.assertIn("if: github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')\n", release)

    def test_release_is_draft_and_never_published(self):
        text, release = self._workflow(), self._job("release")
        for needed in ("gh release create", "--draft", "--verify-tag", "--notes-file",
                       "gh release upload", "--clobber", "already published"):
            self.assertIn(needed, release)
        self.assertIn('test "$count" -eq 3', release)
        self.assertIn("select(.tag_name == env.GITHUB_REF_NAME)", release)
        self.assertRegex(release, r"found=\$\(gh api .*\| \.draft\"\)")
        self.assertRegex(release, r"(?m)^\s*false\) .*already published.*; exit 1 ;;$")
        self.assertRegex(release, r"(?m)^\s*\*\) .*; exit 1 ;;$")
        for banned in ("--draft=false", "gh release edit", "gh release delete",
                       "softprops/action-gh-release", "actions/create-release"):
            self.assertNotIn(banned, text)
        self.assertNotRegex(text, r"(?m)^\s*uses:\s*\S*release\S*")

    def test_release_asset_names_match_the_published_scheme(self):
        release = self._job("release")
        for os_arch, ext, final in (("ubuntu-24.04-x64", "tar.gz", "linux-x64.tar.gz"),
                                    ("windows-latest-x64", "zip", "windows-x64.zip"),
                                    ("macos-15-arm64", "zip", "macos-arm64.zip")):
            self.assertIn(f'cp "artifacts/Ohrin-$SHA-{os_arch}/Ohrin-{os_arch}.{ext}" "out/Ohrin-$version-{final}"\n',
                          release)

    def test_tag_must_match_version(self):
        text = self._workflow()
        self.assertIn("startsWith(github.ref, 'refs/tags/')", self._job("build"))
        for job in ("build", "release"):
            self.assertIn('"$GITHUB_REF_NAME" = "v$version"', self._job(job))
        self.assertNotIn("github.ref_name", text)
        self.assertNotIn("${{ github.event.", text)

    def test_upload_artifact_overwrites_on_rerun(self):
        self.assertIn("overwrite: true", self._job("build"))

    def test_build_workflow_runs_self_test_on_every_os(self):
        text = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
        for os_name in ("ubuntu-24.04", "windows-latest", "macos-15"):
            self.assertIn(os_name, text)
        self.assertIn("dist/Ohrin/Ohrin --self-test --self-test-report st.json", text)
        self.assertIn("dist/Ohrin.app/Contents/MacOS/Ohrin --self-test --self-test-report st.json", text)
        self.assertGreaterEqual(text.count("OHRIN_SELFTEST_STRICT"), 2)
        self.assertIn("'--self-test-report'", text)
        self.assertRegex(text, r"Self-test \(macOS\)")
        self.assertIn("Start-Process", text)
        self.assertIn("-Wait -PassThru", text)
        self.assertIn("st.json", text)

    def test_build_workflow_artifact_name_has_no_slash(self):
        text = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
        self.assertNotIn("github.ref_name", text)
        self.assertIn("Ohrin-${{ github.sha }}-${{ matrix.os }}-${{ matrix.arch }}", text)

    def test_torch_pinned_to_patched_floor_in_workflows(self):
        for name in ("build.yml", "ci.yml"):
            text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            self.assertNotIn("torch>=2.2", text, name)
            self.assertIn("torch>=2.13.0", text, name)

    def test_build_workflow_pr_paths_cover_sources(self):
        text = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
        for path in ("packaging/**", "ohrin/**", "web/**", "tests/**", "requirements*.txt",
                     ".github/workflows/build.yml"):
            self.assertIn(f'"{path}"', text)

    def test_windows_installs_ffmpeg_and_linux_has_gir_packages(self):
        text = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
        self.assertIn("choco install ffmpeg -y --no-progress", text)
        self.assertIn("gir1.2-girepository-3.0", text)
        self.assertIn("libwebkit2gtk-4.1-0", text)

    def test_bundle_identifier_is_final(self):
        spec = (PACKAGING / "ohrin.spec").read_text(encoding="utf-8")
        self.assertIn('bundle_identifier="io.github.adamafzainizam.ohrin"', spec)
        self.assertNotIn("OWNER", spec)


if __name__ == "__main__":
    unittest.main()
