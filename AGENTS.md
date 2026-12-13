# Stable 0.5 SDK maintenance

- Base this maintenance candidate on the reviewed published 0.5 lineage; do not merge the broader 0.6 tree into a patch release.
- AI requests are metered. Keep their bounded model timeout separate from ordinary reads and never automatically replay an ambiguous timeout.
- Preserve the 43 published frontend assets through the pinned carrier/asset manifest and fixed runtime-reference archive epoch. Verify current source SHA independently. This Python-only build does not recompile the frontend; verify downloaded Actions artifacts before upload.
- A local wheel or draft PR does not approve PyPI publication or public AI admission. Keep package builds separate from PyPI credentials; require the reviewed full source SHA and exact wheel/sdist hashes before upload. Default dispatch builds only. A separate publish dispatch must reuse the reviewed successful run from this repository and exact commit, with no package rebuild. Branch rehearsals must never publish.
- For FILE and chart uploads, report the exact byte length, honor conditional ticket headers, and call completion only after a successful storage response.
