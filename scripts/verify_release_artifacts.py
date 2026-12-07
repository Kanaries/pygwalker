"""Verify the reviewed source and distributions before any PyPI upload."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener


class VerificationError(ValueError):
    pass


def checked_hex(value, length, stage):
    if not isinstance(value, str):
        raise VerificationError(stage)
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


def verify_packages(directory, reference, expected_wheel="", expected_sdist="", *, build_only=False):
    release = publication_ref(reference) and not build_only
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


def positive_id(value, stage):
    if not re.fullmatch("[1-9][0-9]{0,19}", str(value)):
        raise VerificationError(stage)
    return int(value)


def verify_build_provenance(run, inventory, *, run_id, repository, repository_id, source):
    """Bind a completed build's artifact to this repository and exact source."""
    if not isinstance(run, dict) or not isinstance(inventory, dict):
        raise VerificationError("build_metadata")
    if not isinstance(run.get("path"), str):
        raise VerificationError("build_run")
    if (run.get("id") != run_id or run.get("status") != "completed" or
            run.get("conclusion") != "success" or run.get("event") != "workflow_dispatch" or
            run.get("path", "").split("@", 1)[0] != ".github/workflows/publish.yml"):
        raise VerificationError("build_run")
    for field in ("repository", "head_repository"):
        repo = run.get(field) or {}
        if (not isinstance(repo, dict) or repo.get("id") != repository_id or
                not isinstance(repo.get("full_name"), str) or repo["full_name"].lower() != repository.lower()):
            raise VerificationError("build_repository")
    verify_source(source, run.get("head_sha", ""))
    artifacts = inventory.get("artifacts")
    if (not isinstance(artifacts, list) or inventory.get("total_count") != len(artifacts) or
            any(not isinstance(item, dict) for item in artifacts)):
        raise VerificationError("artifact_pagination")
    matches = [item for item in artifacts if item.get("name") == "pygwalker"]
    if len(matches) != 1:
        raise VerificationError("artifact_inventory")
    artifact = matches[0]
    origin = artifact.get("workflow_run") or {}
    if (not isinstance(origin, dict) or artifact.get("expired") is not False or
            not isinstance(artifact.get("size_in_bytes"), int) or
            artifact["size_in_bytes"] <= 0 or origin.get("id") != run_id or
            origin.get("repository_id") != repository_id or
            origin.get("head_repository_id") != repository_id):
        raise VerificationError("artifact_origin")
    verify_source(source, origin.get("head_sha", ""))
    return {"artifact_id": positive_id(artifact.get("id"), "artifact_id"), "artifact_run_id": run_id}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise VerificationError("api_redirect")


def github_json(path):
    token = os.environ.get("GH_TOKEN", "")
    if not token or os.environ.get("GITHUB_SERVER_URL") != "https://github.com":
        raise VerificationError("github_context")
    request = Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "pygwalker-release-verifier",
    })
    with build_opener(NoRedirect()).open(request, timeout=20) as response:
        return json.load(response)


def build_provenance(source):
    if not publication_ref(os.environ.get("GITHUB_REF", "")):
        raise VerificationError("publication_ref")
    # Validate user-provided hashes before any authenticated API read.
    checked_hex(os.environ.get("EXPECTED_WHEEL_SHA256", ""), 64, "wheel_sha")
    checked_hex(os.environ.get("EXPECTED_SDIST_SHA256", ""), 64, "sdist_sha")
    run_id = positive_id(os.environ.get("ARTIFACT_RUN_ID", ""), "build_run_id")
    repository_id = positive_id(os.environ.get("GITHUB_REPOSITORY_ID", ""), "repository_id")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*", repository):
        raise VerificationError("repository")
    prefix = "/repos/" + repository + "/actions/runs/" + str(run_id)
    return verify_build_provenance(github_json(prefix), github_json(prefix + "/artifacts?per_page=100"),
                                   run_id=run_id, repository=repository, repository_id=repository_id,
                                   source=source)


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
    parser.add_argument("phase", choices=("source", "inspect", "provenance", "packages"))
    args = parser.parse_args()
    try:
        result = source_context()
        if args.phase == "provenance":
            result.update(build_provenance(result["source_sha"]))
            write_outputs({key: result[key] for key in ("artifact_id", "artifact_run_id")})
        elif args.phase in ("inspect", "packages"):
            result.update(verify_packages(
                Path("dist"), os.environ.get("GITHUB_REF", ""),
                os.environ.get("EXPECTED_WHEEL_SHA256", ""),
                os.environ.get("EXPECTED_SDIST_SHA256", ""),
                build_only=args.phase == "inspect",
            ))
            write_outputs({"publish_allowed": result["publish_allowed"]})
        else:
            write_outputs({"source_date_epoch": result["source_date_epoch"]})
        print(json.dumps(result, sort_keys=True))
        return 0
    except VerificationError as error:
        print("release_verification_failed:" + str(error), file=sys.stderr)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        print("release_verification_failed:io", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
