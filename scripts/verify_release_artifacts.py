"""Verify the reviewed source and distributions before any PyPI upload."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


class VerificationError(ValueError):
    pass


def checked_hex(value, length, stage):
    normalized = value.lower()
    if not re.fullmatch("[0-9a-f]{%d}" % length, normalized):
        raise VerificationError(stage)
    return normalized


def verify_source(expected, actual):
    expected = checked_hex(expected, 40, "source_sha")
    actual = checked_hex(actual, 40, "source_sha")
    if expected != actual:
        raise VerificationError("source_mismatch")
    return actual


def publication_ref(reference):
    if reference == "refs/heads/main":
        return True
    if reference.startswith("refs/tags/") and reference[len("refs/tags/"):]:
        return True
    if reference.startswith("refs/heads/") and reference[len("refs/heads/"):]:
        return False
    raise VerificationError("ref")


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_packages(directory, reference, expected_wheel="", expected_sdist=""):
    release = publication_ref(reference)
    if release and (not expected_wheel or not expected_sdist):
        raise VerificationError("reviewed_hashes_required")
    expected = {
        "wheel": checked_hex(expected_wheel, 64, "wheel_sha") if expected_wheel else None,
        "sdist": checked_hex(expected_sdist, 64, "sdist_sha") if expected_sdist else None,
    }
    files = list(directory.iterdir())
    if len(files) != 2 or any(path.is_symlink() or not path.is_file() for path in files):
        raise VerificationError("distribution_inventory")
    wheels = [path for path in files if path.name.endswith(".whl")]
    sdists = [path for path in files if path.name.endswith(".tar.gz")]
    if len(wheels) != 1 or len(sdists) != 1:
        raise VerificationError("distribution_inventory")
    wheel, sdist = wheels[0], sdists[0]
    parts = wheel.name[:-4].split("-")
    if len(parts) != 5 or parts[0] != "pygwalker" or not parts[1]:
        raise VerificationError("distribution_names")
    if sdist.name != "pygwalker-" + parts[1] + ".tar.gz":
        raise VerificationError("distribution_names")
    distributions = {}
    for kind, path in (("wheel", wheel), ("sdist", sdist)):
        digest = sha256_file(path)
        if expected[kind] is not None and digest != expected[kind]:
            raise VerificationError(kind + "_mismatch")
        distributions[kind] = {"file": path.name, "sha256": digest, "bytes": path.stat().st_size}
    return {"publish_allowed": release, "distributions": distributions}


def source_context():
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.PIPE, text=True).strip()
    source = verify_source(os.environ.get("EXPECTED_SOURCE_SHA", ""), actual)
    if os.environ.get("GITHUB_SHA"):
        verify_source(source, os.environ["GITHUB_SHA"])
    epoch = subprocess.check_output(["git", "show", "-s", "--format=%ct", "HEAD"], stderr=subprocess.PIPE, text=True).strip()
    if not re.fullmatch("[0-9]{1,12}", epoch):
        raise VerificationError("source_epoch")
    return {"source_sha": source, "source_date_epoch": epoch}


def write_outputs(values):
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as stream:
            for name, value in values.items():
                stream.write(name + "=" + str(value).lower() + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("source", "packages"))
    args = parser.parse_args()
    try:
        result = source_context()
        if args.phase == "packages":
            result.update(verify_packages(
                Path("dist"), os.environ.get("GITHUB_REF", ""),
                os.environ.get("EXPECTED_WHEEL_SHA256", ""),
                os.environ.get("EXPECTED_SDIST_SHA256", ""),
            ))
            write_outputs({"publish_allowed": result["publish_allowed"]})
        else:
            write_outputs({"source_date_epoch": result["source_date_epoch"]})
        print(json.dumps(result, sort_keys=True))
        return 0
    except VerificationError as error:
        print("release_verification_failed:" + str(error), file=sys.stderr)
    except (OSError, subprocess.SubprocessError):
        print("release_verification_failed:io", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
