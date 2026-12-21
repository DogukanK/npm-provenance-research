#!/usr/bin/env bash
# Run the real pnpm check on the twelve cases the simulation was checked against.
# Nothing is installed: --lockfile-only resolves and stops, --ignore-scripts is belt and braces.
set -uo pipefail
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"
printf 'trustPolicy: no-downgrade\nminimumReleaseAge: 0\n' > pnpm-workspace.yaml
echo '{"name":"no-downgrade-check","version":"0.0.0","private":true}' > package.json

fail=0
check() { # check <package@version> <refused|installed>
  out=$(npx -y pnpm@11.29.1 add "$1" --ignore-scripts --lockfile-only 2>&1)
  if grep -q ERR_PNPM_TRUST_DOWNGRADE <<<"$out"; then got=refused; else got=installed; fi
  [ "$got" = "$2" ] || fail=1
  printf '%-34s %-10s (expected %s)\n' "$1" "$got" "$2"
  grep -o 'Earlier versions had.*this version has[^.]*' <<<"$out" | sed 's/^/    /'
}
check axios@0.30.3  refused
check uuid@13.0.1   refused
check nanoid@3.3.14 refused
check vite@5.4.21   refused
check pnpm@11.0.0   refused
check axios@1.13.4  installed
check rxjs@7.8.2    installed
# trusted publisher without provenance counts as no evidence
check @smithy/types@4.17.1           refused
check @smithy/core@3.33.1            refused
check @smithy/is-array-buffer@4.5.1  refused
# staged publishes (approved with 2FA) rank above the trusted publisher
check @noble/hashes@1.8.1            installed
check @hono/node-server@1.19.15      installed
exit $fail
