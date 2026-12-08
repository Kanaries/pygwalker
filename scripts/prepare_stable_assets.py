"""Reuse the reviewed published frontend without installing or importing its wheel."""

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile


class AssetError(ValueError):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare_assets(wheel, root, manifest):
    if digest(wheel.read_bytes()) != manifest["wheelSha256"]:
        raise AssetError("wheel_digest")
    expected = {item["path"]: item for item in manifest["assets"]}
    if not expected or len(expected) != len(manifest["assets"]):
        raise AssetError("manifest_inventory")
    for name in expected:
        path = PurePosixPath(name)
        if (not name.startswith("pygwalker/templates/dist/") or path.is_absolute() or
                ".." in path.parts or "\\" in name or str(path) != name):
            raise AssetError("asset_path")
    payload = {}
    with zipfile.ZipFile(wheel) as archive:
        entries = [entry for entry in archive.infolist()
                   if entry.filename.startswith("pygwalker/templates/dist/") and not entry.is_dir()]
        if len(entries) != len(expected) or {entry.filename for entry in entries} != set(expected):
            raise AssetError("archive_inventory")
        for entry in entries:
            item = expected[entry.filename]
            if stat.S_ISLNK(entry.external_attr >> 16) or entry.file_size != item["bytes"]:
                raise AssetError("asset_metadata")
            data = archive.read(entry)
            if digest(data) != item["sha256"]:
                raise AssetError("asset_digest")
            payload[entry.filename] = data
    # Validate all destinations before any write. Never overwrite a tracked template
    # or follow a preexisting symlink out of the checkout.
    root = root.resolve(strict=True)
    for name, data in payload.items():
        target = root / name
        current = target
        while current != root:
            if current.is_symlink():
                raise AssetError("destination_symlink")
            current = current.parent
        if target.exists() and (not target.is_file() or target.read_bytes() != data):
            raise AssetError("destination_mismatch")
        if any(parent.exists() and not parent.is_dir() for parent in target.parents if parent != root):
            raise AssetError("destination_parent")
    for name, data in payload.items():
        target = root / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(data)
            target.chmod(0o644)
    for name, data in payload.items():
        target = root / name
        if target.is_symlink() or target.read_bytes() != data:
            raise AssetError("destination_readback")
    return {"assetsVerified": len(payload), "publishedWheelSha256": manifest["wheelSha256"],
            "freshFrontendBuild": False}


def verify_candidate_version(root, expected):
    tree = ast.parse((root / "pygwalker/__init__.py").read_text())
    versions = [node.value.value for node in tree.body
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                and any(isinstance(target, ast.Name) and target.id == "__version__" for target in node.targets)]
    if versions != [expected]:
        raise AssetError("candidate_version")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("wheel", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(Path(__file__).with_name("stable-assets.json").read_text())
        verify_candidate_version(Path.cwd(), manifest["candidateVersion"])
        epoch = manifest["sourceDateEpoch"]
        if type(epoch) is not int or not 315532800 <= epoch < 10 ** 12:
            raise AssetError("release_epoch")
        result = prepare_assets(args.wheel, Path.cwd(), manifest)
        result["sourceDateEpoch"] = epoch
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
                stream.write("source_date_epoch=" + str(epoch) + "\n")
        print(json.dumps(result, sort_keys=True))
        return 0
    except AssetError as error:
        print("stable_assets_failed:" + str(error), file=sys.stderr)
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError, SyntaxError):
        print("stable_assets_failed:io", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
