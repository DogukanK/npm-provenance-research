# npm trust downgrades in the top 1000 packages

pnpm has a setting that would have stopped the March 2026 axios compromise: `trustPolicy: no-downgrade`.
I turned it on. It also refuses the legitimate patch the axios maintainer shipped six weeks before the attack, and it refuses pnpm itself.

```
# pnpm 11.29.1, trustPolicy: no-downgrade, output trimmed
$ pnpm add axios@0.30.3
[ERR_PNPM_TRUST_DOWNGRADE] High-risk trust downgrade for "axios@0.30.3" (possible package takeover)
Earlier versions had trusted publisher, but this version has no trust evidence.

$ pnpm add pnpm@11.0.0
[ERR_PNPM_TRUST_DOWNGRADE] High-risk trust downgrade for "pnpm@11.0.0" (possible package takeover)
Earlier versions had trusted publisher, but this version has provenance attestation.
```

Neither is an attack. In the registry they look the same as one: a package that publishes from CI with a trusted publisher, then publishes a version without it.

This repo is the measurement behind the write-up
[The setting that would have stopped the axios attack also blocks axios's own patch](https://kurnaz.dev/en/writing/npm-trust-downgrade).

## What I found

Snapshot of December 16, 2026. The sample is the 1000 most downloaded npm packages (ecosyste.ms, last-month downloads).

| Question | Answer |
|---|---|
| Packages that adopted trusted publishing and later shipped a stable release without it | 19 |
| Those releases | 44 |
| Of them, patches to an older major | 26 |
| Stable versions `no-downgrade` would refuse, all time | 200, in 48 packages |
| Same, published in the last 12 months | 50, in 24 packages |
| Packages whose `latest` would be refused | 0 |

![Releases without trusted publishing after the package adopted it, per package](docs/chart.svg)

The usual story is a backport. The release workflow lives on the main branch, an older major needs an urgent patch, that branch has no trusted publishing workflow, and the patch goes out with a token.

<!-- table:start -->
| Package | First trusted publishing release | Later, provenance only | Later, no trust evidence | Published | Older-major patches |
|---|---|---|---|---|---|
| pnpm | 10.20.0 (2025-10-28) | 11.0.0, 11.0.1, 11.0.2, 11.0.3, 11.0.4, 11.0.5, 11.0.6 | 10.34.0, 10.34.1, 10.34.2, 10.34.3, 10.34.4, 10.34.5 | 2026-04-28 to 2026-07-10 | 6 of 13 |
| vite | 7.1.3 (2025-08-19) | 7.0.7, 6.3.6, 5.4.20, 6.3.7, 6.4.0, 7.0.8, 6.4.1, 5.4.21 | - | 2025-09-08 to 2025-10-20 | 6 of 8 |
| tinyexec | 1.0.2 (2025-11-04) | 1.2.1, 1.2.2 | 1.2.0 | 2026-05-23 | 0 of 3 |
| encodeurl | 3.0.0 (2026-10-29) | - | 1.0.3, 2.0.2 | 2026-11-12 | 2 of 2 |
| fastq | 1.20.0 (2025-12-23) | - | 1.20.2, 1.20.4 | 2026-08-28 to 2026-12-14 | 0 of 2 |
| protobufjs | 7.5.6 (2026-04-28) | - | 6.11.6, 8.6.2 | 2026-05-03 to 2026-06-09 | 1 of 2 |
| rollup | 4.52.4 (2025-10-03) | - | 2.80.0, 3.30.0 | 2026-02-22 | 2 of 2 |
| @hono/node-server | 2.0.6 (2026-06-22) | - | 1.19.15 | 2026-07-24 | 1 of 1 |
| @noble/hashes | 2.2.0 (2026-04-11) | - | 1.8.1 | 2026-12-07 | 1 of 1 |
| @octokit/openapi-types | 28.0.0 (2026-08-01) | - | 29.0.0 | 2026-08-27 | 0 of 1 |
| @smithy/core | 3.24.6 (2026-06-01) | - | 3.33.0 | 2026-08-14 | 0 of 1 |
| @smithy/node-http-handler | 4.7.6 (2026-06-01) | - | 4.11.0 | 2026-08-14 | 0 of 1 |
| axios | 1.13.4 (2026-01-27) | - | 0.30.3 | 2026-02-18 | 1 of 1 |
| fast-xml-parser | 5.9.1 (2026-06-17) | - | 4.5.7 | 2026-07-02 | 1 of 1 |
| nanoid | 5.1.12 (2026-06-18) | - | 3.3.14 | 2026-06-20 | 1 of 1 |
| pino | 9.9.1 (2025-09-03) | - | 9.14.0 | 2025-10-18 | 1 of 1 |
| tailwind-merge | 3.4.0 (2025-11-09) | - | 2.6.1 | 2026-01-30 | 1 of 1 |
| undici | 7.16.0 (2025-09-09) | - | 6.22.0 | 2025-10-03 | 1 of 1 |
| uuid | 14.0.0 (2026-04-19) | - | 13.0.1 | 2026-04-29 | 1 of 1 |
<!-- table:end -->

"Provenance only" means the build was signed in CI but the publish did not go through the trusted publisher. "No trust evidence" means neither. Every row is a legitimate release as far as I know. The point is that an account takeover would produce the same row.

More numbers from the same snapshot (how many packages have provenance at all, install hooks, the September 2025 phishing victims) are in [docs/FINDINGS.md](docs/FINDINGS.md).

## Check it yourself

The pnpm result needs nothing from this repo but one script. It resolves twelve packages with pnpm 11.29.1 and `trustPolicy: no-downgrade`, installs nothing, and prints what pnpm said:

    ./reproduce-pnpm.sh

    axios@0.30.3                       refused
    uuid@13.0.1                        refused
    nanoid@3.3.14                      refused
    vite@5.4.21                        refused
    pnpm@11.0.0                        refused
    axios@1.13.4                       installed
    rxjs@7.8.2                         installed
    @smithy/types@4.17.1               refused
    @smithy/core@3.33.1                refused
    @smithy/is-array-buffer@4.5.1      refused
    @noble/hashes@1.8.1                installed
    @hono/node-server@1.19.15          installed

The last five are there because my first model got them wrong. pnpm ranks four levels, not three: staged publish (a release approved with 2FA, `_npmUser.approver` in the registry), trusted publisher, provenance, none. And a trusted publisher only counts when the version also has provenance. `@smithy/types@4.17.1` went out through a trusted publisher with no attestation, so pnpm sees no evidence and refuses it. `@noble/hashes@1.8.1` was a staged publish from a personal account, so pnpm lets it through.

The registry numbers need Python 3 and no dependencies:

    python3 scripts/collect.py      # reads data/top1000.json, writes data/data.json (about 24 MB, not committed)
    python3 scripts/analyze.py      # writes data/results.json
    python3 scripts/drill_tp.py     # writes data/tp_then_token.json
    python3 scripts/nodowngrade.py  # writes data/nodowngrade.json
    python3 scripts/report.py       # redraws docs/chart.svg and the table above

Run them from the repository root.

`scripts/collect.py` reads public registry metadata only: publish dates, `_npmUser`, `_npmUser.trustedPublisher`, `_npmUser.approver` and `dist.attestations`. No package is installed and no tarball is downloaded. The registry changes every day, so a fresh run will not match the December 16 snapshot exactly.

You can also check a single version by hand:

    curl -s https://registry.npmjs.org/axios/0.30.3 | jq '{user: ._npmUser.name, trustedPublisher: (._npmUser.trustedPublisher != null), attestations: (.dist.attestations != null)}'

## Layout

    reproduce-pnpm.sh   the twelve pnpm installs
    scripts/            collection and analysis (Python 3, no dependencies)
    data/               the package list and the results as JSON
    docs/               the chart and the extra numbers
    extras/             the GitHub settings for my own package

## Limitations

- `scripts/nodowngrade.py` is my implementation of the rule in pnpm's error message and release notes, not pnpm's code. It agrees with pnpm 11.29.1 on the twelve cases above. It ignores `trustPolicyExclude` and `trustPolicyIgnoreAfter`.
- Two of the 44 releases in the table (`@noble/hashes@1.8.1`, `@hono/node-server@1.19.15`) were staged publishes. They did not go through the trusted publisher, but pnpm accepts them.
- The staged publish flag was read on December 21 for the versions in the December 16 snapshot. A version's flag does not change after publish.
- Prereleases are left out. pnpm seems to do the same: rxjs@7.8.2 installs although 8.0.0-alpha versions with provenance came first.
- "Older-major patch" means a release published when a higher major already existed.
- Attestation presence is read from the registry record, not verified cryptographically.
- A release without provenance is not a vulnerability. Whether a package's token path is open today is a setting nobody outside can see. These numbers only say the path was used.

## My own package

[extras/wrapped-settings.sh](extras/wrapped-settings.sh) is what I applied to my own package, wrapped-for-claude, after looking at this data: release tags only I can create and nobody can move, and an npm environment that waits for my approval before every publish.

## License

MIT
