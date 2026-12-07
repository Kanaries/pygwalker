"""Exercise the upload boundary without importing or executing the package."""

import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/verify_release_artifacts.py"
spec = importlib.util.spec_from_file_location("release_verifier", SCRIPT)
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class ReleaseArtifactsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.dist = self.root / "dist"
        self.dist.mkdir()
        self.wheel = self.dist / "pygwalker-0.5.0.4-py3-none-any.whl"
        self.sdist = self.dist / "pygwalker-0.5.0.4.tar.gz"
        self.wheel.write_bytes(b"reviewed wheel")
        self.sdist.write_bytes(b"reviewed source distribution")
        self.hashes = [hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in (self.wheel, self.sdist)]

    def verify(self, ref="refs/heads/main"):
        return verifier.verify_packages(self.dist, ref, *self.hashes)

    def test_exact_packages_and_eligible_refs(self):
        for ref in ("refs/heads/main", "refs/tags/v0.5.0.4"):
            with self.subTest(ref=ref):
                result = self.verify(ref)
                self.assertTrue(result["publish_allowed"])
                self.assertEqual(result["distributions"]["wheel"]["sha256"], self.hashes[0])

    def test_branch_build_never_authorizes_publication(self):
        for hashes in (self.hashes, ("", "")):
            result = verifier.verify_packages(self.dist, "refs/heads/codex/rehearsal", *hashes)
            self.assertFalse(result["publish_allowed"])

    def test_release_requires_both_reviewed_hashes(self):
        for ref in ("refs/heads/main", "refs/tags/v0.5.0.4"):
            for hashes in (("", ""), (self.hashes[0], ""), ("", self.hashes[1])):
                with self.subTest(ref=ref, hashes=hashes):
                    with self.assertRaisesRegex(verifier.VerificationError, "^reviewed_hashes_required$"):
                        verifier.verify_packages(self.dist, ref, *hashes)

    def test_changed_artifacts_fail_independently(self):
        for index, path in enumerate((self.wheel, self.sdist)):
            original = path.read_bytes()
            path.write_bytes(original + b"replacement")
            with self.assertRaisesRegex(verifier.VerificationError, "^" + ("wheel", "sdist")[index] + "_mismatch$"):
                self.verify()
            path.write_bytes(original)

    def test_extra_file_directory_or_symlink_fails(self):
        extra = self.dist / "extra"
        for kind in ("file", "directory", "symlink"):
            if kind == "file":
                extra.write_bytes(b"unreviewed")
            elif kind == "directory":
                extra.mkdir()
            else:
                extra.symlink_to(self.wheel)
            with self.assertRaisesRegex(verifier.VerificationError, "^distribution_inventory$"):
                self.verify()
            extra.rmdir() if kind == "directory" else extra.unlink()
        self.wheel.unlink()
        self.wheel.symlink_to(self.sdist)
        with self.assertRaisesRegex(verifier.VerificationError, "^distribution_inventory$"):
            self.verify()

    def test_mismatched_distribution_versions_fail(self):
        self.sdist.rename(self.dist / "pygwalker-0.5.0.3.tar.gz")
        with self.assertRaisesRegex(verifier.VerificationError, "^distribution_names$"):
            self.verify()

    def test_source_and_malformed_input_fail_closed(self):
        self.assertEqual(verifier.verify_source("A" * 40, "a" * 40), "a" * 40)
        for expected in ("", "a" * 39, "$(untrusted)", "a" * 40 + "\ninjection"):
            with self.assertRaisesRegex(verifier.VerificationError, "^source_sha$"):
                verifier.verify_source(expected, "a" * 40)
        with self.assertRaisesRegex(verifier.VerificationError, "^source_mismatch$"):
            verifier.verify_source("b" * 40, "a" * 40)
        for ref in ("", "refs/pull/1/merge", "refs/tags/", "refs/heads/"):
            with self.assertRaisesRegex(verifier.VerificationError, "^ref$"):
                self.verify(ref)
        self.hashes[0] = "untrusted-hash-input"
        with self.assertRaisesRegex(verifier.VerificationError, "^wheel_sha$"):
            self.verify()

    def test_cli_rechecks_checkout_and_emits_no_output_on_failure(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=Fixture",
                        "-c", "user.email=fixture@example.invalid", "commit", "--allow-empty", "-qm", "fixture"], check=True)
        head = subprocess.check_output(["git", "-C", str(self.root), "rev-parse", "HEAD"], text=True).strip()
        output = self.root / "outputs"
        env = {**os.environ, "EXPECTED_SOURCE_SHA": head, "GITHUB_SHA": head,
               "GITHUB_REF": "refs/heads/main", "GITHUB_OUTPUT": str(output),
               "EXPECTED_WHEEL_SHA256": self.hashes[0], "EXPECTED_SDIST_SHA256": self.hashes[1]}
        def run():
            return subprocess.run([sys.executable, str(SCRIPT), "packages"], cwd=self.root,
                                  env=env, text=True, capture_output=True)
        result = run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(output.read_text(), "publish_allowed=true\n")
        output.unlink()
        for key, value, reason in (("GITHUB_SHA", "b" * 40, "source_mismatch"),
                                   ("EXPECTED_WHEEL_SHA256", "PRIVATE_UNTRUSTED_INPUT", "wheel_sha")):
            saved = env[key]
            env[key] = value
            result = run()
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertEqual(result.stderr.strip(), "release_verification_failed:" + reason)
            self.assertFalse(output.exists())
            env[key] = saved


if __name__ == "__main__":
    unittest.main()
