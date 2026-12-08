"""Verify frozen assets without executing code from the carrier wheel."""

import hashlib
import importlib.util
import io
import json
import os
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/prepare_stable_assets.py"
spec = importlib.util.spec_from_file_location("stable_assets", SCRIPT)
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)
PREFIX = "pygwalker/templates/dist/"


class StableAssetsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "checkout"
        self.root.mkdir()
        self.wheel = self.root.parent / "carrier.whl"
        self.data = {PREFIX + "app.js": b"reviewed script", PREFIX + "nested/index.d.ts": b"reviewed types"}
        self.write_wheel(list(self.data.items()))

    def write_wheel(self, entries):
        with zipfile.ZipFile(self.wheel, "w") as archive:
            for name, content in entries:
                archive.writestr(name, content)
        self.manifest = {"wheelSha256": hashlib.sha256(self.wheel.read_bytes()).hexdigest(),
                         "assets": [{"path": name, "sha256": hashlib.sha256(data).hexdigest(),
                                     "bytes": len(data)} for name, data in self.data.items()]}

    def prepare(self):
        return assets.prepare_assets(self.wheel, self.root, self.manifest)

    def test_exact_assets_only_and_repeat_is_safe(self):
        template = self.root / "pygwalker/templates/index.html"
        template.parent.mkdir(parents=True)
        template.write_bytes(b"source template")
        self.assertEqual(self.prepare()["assetsVerified"], 2)
        for name, data in self.data.items():
            self.assertEqual((self.root / name).read_bytes(), data)
        self.assertEqual(template.read_bytes(), b"source template")
        self.assertFalse(self.prepare()["freshFrontendBuild"])

    def test_changed_wheel_fails_before_writing(self):
        self.wheel.write_bytes(self.wheel.read_bytes() + b"replacement")
        with self.assertRaisesRegex(assets.AssetError, "^wheel_digest$"):
            self.prepare()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_missing_extra_duplicate_or_changed_asset_fails_before_writing(self):
        entries = list(self.data.items())
        for variant in (entries[:-1], entries + [(PREFIX + "extra.js", b"extra")],
                        [(entries[0][0], b"changed")] + entries[1:]):
            self.write_wheel(variant)
            with self.assertRaises(assets.AssetError):
                self.prepare()
            self.assertEqual(list(self.root.iterdir()), [])
        self.write_wheel(entries)
        self.manifest["assets"].append(self.manifest["assets"][0])
        with self.assertRaisesRegex(assets.AssetError, "^manifest_inventory$"):
            self.prepare()

    def test_traversal_manifest_cannot_escape_checkout(self):
        self.data = {PREFIX + "../../../escape": b"untrusted"}
        self.write_wheel(list(self.data.items()))
        with self.assertRaisesRegex(assets.AssetError, "^asset_path$"):
            self.prepare()
        self.assertFalse((self.root / "escape").exists())

    def test_existing_mismatch_or_parent_symlink_is_not_overwritten(self):
        target = self.root / (PREFIX + "nested/index.d.ts")
        target.parent.mkdir(parents=True)
        target.write_bytes(b"parallel edit")
        with self.assertRaisesRegex(assets.AssetError, "^destination_mismatch$"):
            self.prepare()
        self.assertEqual(target.read_bytes(), b"parallel edit")
        self.assertFalse((self.root / (PREFIX + "app.js")).exists())
        target.unlink()
        target.parent.rmdir()
        target.parent.symlink_to(self.root.parent, target_is_directory=True)
        with self.assertRaisesRegex(assets.AssetError, "^destination_symlink$"):
            self.prepare()

    def test_archive_symlink_is_refused(self):
        info = zipfile.ZipInfo(PREFIX + "app.js")
        info.create_system = 3
        info.external_attr = 0o120777 << 16
        self.write_wheel([(info, self.data[PREFIX + "app.js"]),
                          (PREFIX + "nested/index.d.ts", self.data[PREFIX + "nested/index.d.ts"])])
        with self.assertRaisesRegex(assets.AssetError, "^asset_metadata$"):
            self.prepare()

    def test_candidate_version_is_read_without_importing_sdk(self):
        path = self.root / "pygwalker/__init__.py"
        path.parent.mkdir()
        path.write_text('__version__ = "0.5.0.4"\nraise RuntimeError("must not execute")\n')
        assets.verify_candidate_version(self.root, "0.5.0.4")
        with self.assertRaisesRegex(assets.AssetError, "^candidate_version$"):
            assets.verify_candidate_version(self.root, "0.6.0")

    def test_cli_emits_epoch_only_after_verified_preparation(self):
        script = self.root.parent / "prepare_stable_assets.py"
        manifest = {**self.manifest, "candidateVersion": "0.5.0.4", "sourceDateEpoch": 1796657738}
        script.with_name("stable-assets.json").write_text(json.dumps(manifest))
        version = self.root / "pygwalker/__init__.py"
        version.parent.mkdir()
        version.write_text('__version__ = "0.5.0.4"\n')
        output = self.root.parent / "outputs"
        original = self.wheel.read_bytes()
        for valid in (False, True):
            self.wheel.write_bytes(original if valid else original + b"replacement")
            stdout, stderr = io.StringIO(), io.StringIO()
            with patch.object(assets, "__file__", str(script)), \
                    patch.object(assets.Path, "cwd", return_value=self.root), \
                    patch.object(assets.sys, "argv", [str(script), str(self.wheel)]), \
                    patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}), \
                    redirect_stdout(stdout), redirect_stderr(stderr):
                result = assets.main()
            if valid:
                self.assertEqual(result, 0)
                self.assertEqual(output.read_text(), "source_date_epoch=1796657738\n")
            else:
                self.assertEqual(result, 1)
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(stderr.getvalue(), "stable_assets_failed:wheel_digest\n")
                self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
