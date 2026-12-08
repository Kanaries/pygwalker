"""Exercise the upload boundary without importing or executing the package."""

import hashlib
from copy import deepcopy
import importlib.util
import io
from contextlib import redirect_stdout, redirect_stderr
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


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

    def test_build_only_on_main_or_tag_does_not_require_hashes_or_publish(self):
        for ref in ("refs/heads/main", "refs/tags/v0.5.0.4"):
            result = verifier.verify_packages(self.dist, ref, build_only=True)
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


class BuildProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        self.run = {"id": 101, "status": "completed", "conclusion": "success",
                    "event": "workflow_dispatch", "path": ".github/workflows/publish.yml",
                    "head_sha": self.sha,
                    "repository": {"id": 55, "full_name": "Kanaries/pygwalker"},
                    "head_repository": {"id": 55, "full_name": "Kanaries/pygwalker"}}
        self.artifact = {"id": 202, "name": "pygwalker", "expired": False, "size_in_bytes": 123,
                         "workflow_run": {"id": 101, "repository_id": 55,
                                          "head_repository_id": 55, "head_sha": self.sha}}
        self.inventory = {"total_count": 1, "artifacts": [self.artifact]}
        self.context = dict(run_id=101, repository="Kanaries/pygwalker", repository_id=55, source=self.sha)

    def verify(self, run=None, inventory=None):
        return verifier.verify_build_provenance(self.run if run is None else run,
                                                self.inventory if inventory is None else inventory,
                                                **self.context)

    def test_successful_exact_build_selects_only_its_artifact(self):
        self.assertEqual(self.verify(), {"artifact_id": 202, "artifact_run_id": 101})
        self.run["path"] += "@refs/heads/codex/rehearsal"
        self.assertEqual(self.verify()["artifact_id"], 202)

    def test_failed_unfinished_other_workflow_or_source_is_refused(self):
        for key, value in (("id", 999), ("status", "in_progress"), ("conclusion", "failure"),
                           ("event", "pull_request"), ("path", ".github/workflows/other.yml"),
                           ("head_sha", "b" * 40), ("head_sha", None), ("path", None)):
            run = deepcopy(self.run)
            run[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(verifier.VerificationError):
                self.verify(run=run)

    def test_forks_and_other_repositories_are_refused(self):
        for field in ("repository", "head_repository"):
            for key, value in (("id", 99), ("full_name", "fork/pygwalker")):
                run = deepcopy(self.run)
                run[field][key] = value
                with self.assertRaisesRegex(verifier.VerificationError, "^build_repository$"):
                    self.verify(run=run)

    def test_expired_duplicate_missing_or_different_origin_artifacts_fail(self):
        mutations = [("expired", True), ("size_in_bytes", 0), ("id", "$(untrusted)")]
        for key, value in mutations:
            item = deepcopy(self.artifact)
            item[key] = value
            with self.assertRaises(verifier.VerificationError):
                self.verify(inventory={"total_count": 1, "artifacts": [item]})
        for key, value in (("id", 999), ("repository_id", 99), ("head_repository_id", 99),
                           ("head_sha", "b" * 40)):
            item = deepcopy(self.artifact)
            item["workflow_run"][key] = value
            with self.assertRaises(verifier.VerificationError):
                self.verify(inventory={"total_count": 1, "artifacts": [item]})
        for inventory in ({"total_count": 0, "artifacts": []},
                          {"total_count": 2, "artifacts": [self.artifact, self.artifact]},
                          {"total_count": 101, "artifacts": [self.artifact]}):
            with self.assertRaises(verifier.VerificationError):
                self.verify(inventory=inventory)

    def test_branch_publish_fails_before_authenticated_api_read(self):
        with patch.dict(os.environ, {"GITHUB_REF": "refs/heads/codex/rehearsal"}), \
                patch.object(verifier, "github_json") as api:
            with self.assertRaisesRegex(verifier.VerificationError, "^publication_ref$"):
                verifier.build_provenance(self.sha)
            api.assert_not_called()

    def test_redirect_cannot_forward_api_credentials(self):
        with self.assertRaisesRegex(verifier.VerificationError, "^api_redirect$"):
            verifier.NoRedirect().redirect_request(None, None, 302, None, None, "https://untrusted.invalid")

    def test_provenance_cli_outputs_only_after_full_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "outputs"
            env = {"GITHUB_REF": "refs/tags/v0.5.0.4", "EXPECTED_WHEEL_SHA256": "a" * 64,
                   "EXPECTED_SDIST_SHA256": "b" * 64, "ARTIFACT_RUN_ID": "101",
                   "GITHUB_REPOSITORY_ID": "55", "GITHUB_REPOSITORY": "Kanaries/pygwalker",
                   "GITHUB_OUTPUT": str(output), "GH_TOKEN": "PRIVATE_TOKEN_SENTINEL"}
            for valid in (False, True):
                inventory = deepcopy(self.inventory)
                if not valid:
                    inventory["artifacts"][0]["expired"] = True
                stdout, stderr = io.StringIO(), io.StringIO()
                with patch.dict(os.environ, env), patch.object(sys, "argv", [str(SCRIPT), "provenance"]), \
                        patch.object(verifier, "source_context", return_value={"source_sha": self.sha}), \
                        patch.object(verifier, "github_json", side_effect=[self.run, inventory]), \
                        redirect_stdout(stdout), redirect_stderr(stderr):
                    result = verifier.main()
                self.assertNotIn(env["GH_TOKEN"], stdout.getvalue() + stderr.getvalue())
                if valid:
                    self.assertEqual(result, 0)
                    self.assertEqual(output.read_text(), "artifact_id=202\nartifact_run_id=101\n")
                else:
                    self.assertEqual(result, 1)
                    self.assertEqual(stdout.getvalue(), "")
                    self.assertEqual(stderr.getvalue(), "release_verification_failed:artifact_origin\n")
                    self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
