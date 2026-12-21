# npm provenance snapshot (16 Dec 2026)

Sample: the 1000 most downloaded npm packages (ecosyste.ms, last-month downloads).
Data: full packuments from registry.npmjs.org (`dist.attestations`, `_npmUser.trustedPublisher`, `_npmUser.approver`, `scripts`, `time`).
Run from the repository root: `python3 scripts/collect.py && python3 scripts/analyze.py` (raw numbers in `data/results.json`).

| Finding | Value |
|---|---|
| Latest version has provenance | 341 / 1000 (34.1%), 36.1% of downloads |
| Latest version published via trusted publishing (OIDC) | 341 (almost the same set) |
| Of the top 20 packages, latest without provenance | 13 |
| Packages hit in the Sept 2025 phishing (chalk, debug, ...) in the top 1000 | 12, none has provenance on latest |
| Ever had provenance | 346 |
| ...then shipped a later stable version without it | 49 (14.2%), 185 versions; 42 of them by a personal account |
| Adopted trusted publishing, later shipped a stable release outside it | 19 (vite, axios, rollup, uuid, undici, pino, nanoid, pnpm ...) |
| ...of those releases, older-major backports | 26 of 44 |
| Latest version with install hooks (pre/post/install) | 3 (esbuild, pnpm, core-js) |

Caveats
- Absence of provenance is not a vulnerability; token publishing may still be locked down by settings that are not public.
- A gap usually means a manual release (often a backport branch), not an attack.
- Install hooks counted from `scripts` only; `binding.gyp` implicit installs are not counted.
- Attestation presence was read from metadata, not cryptographically verified.
