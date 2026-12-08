# Stable SDK artifact release

The manual `Publish PyPI` workflow has two operations. Its default `build` operation never uses the PyPI credential. The `publish` operation downloads an already reviewed build and does not compile JavaScript, build Python packages, or install package dependencies.

1. Dispatch `build` on the exact candidate commit, supplying its full `expected_source_sha`. Download the resulting `pygwalker` artifact containing one wheel and one matching sdist. Retain the successful run ID and both SHA256 hashes.
2. Review the actual downloaded distributions. Check their source, version, Python payload, frontend assets, metadata and license against the accepted candidate. Complete acceptance for any changed runtime payload before approving those bytes. The build reuses the 43 compiled assets from the published 0.5.0.3 wheel, validating its pinned SHA256 and each asset against scripts/stable-assets.json without installing or importing the carrier. It refuses existing mismatched files, symlinks and unsafe paths. Source templates remain in the reviewed candidate. It runs no npm/yarn frontend build.
3. Dispatch `publish` only after that review, from main or a release tag pointing to the **same commit** as the build. Supply `artifact_run_id`, `expected_source_sha`, `expected_wheel_sha256` and `expected_sdist_sha256`. The stable patch must keep its reviewed 0.5 lineage; do not merge the broader 0.6 main tree to obtain a publishing ref.
4. Verify the resulting PyPI files and hashes independently. An existing-version conflict or ambiguous upload outcome requires checking the registry before another attempt. Do not delete an existing release or silently substitute another package.

The publisher rejects incomplete/failed builds, other workflows, forks, source mismatches, expired or ambiguous artifacts, incomplete artifact inventories, and changed package hashes. It uses read-only Actions access to select the artifact from this repository. It does not fall back to a latest run or rebuild an expired artifact. A replacement build requires a new artifact review.

The manifest fixes SOURCE_DATE_EPOCH to the reviewed runtime commit 26cfff3 timestamp, independently of the current workflow source SHA. Build tools are pinned to build1.6.1, hatchling1.33.0 and hatch-jupyter-builder0.10.0; this is not a fully locked transitive build environment. Compare the resulting archive to the hosted-tested wheel, not only the source tree. The tested local wheel is not itself an Actions artifact; a hosted build must be downloaded and verified before it can be selected for upload.

Run the release-boundary checks without importing the SDK:

```sh
python3 -m unittest discover -s tests -p test_release_artifacts.py -v
python3 -m unittest discover -s tests -p test_stable_assets.py -v
```
