"""Collect per-version provenance / publisher / install-script facts for the top npm packages.

Reads data/top1000.json, fetches each full packument from the public registry and writes data/data.json.
Run every script from the repository root.
Only public registry metadata is read; no tarballs are downloaded.
"""
import json, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

INSTALL_HOOKS = ("preinstall", "install", "postinstall")


def fetch(name):
    url = "https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@")
    req = urllib.request.Request(url, headers={"User-Agent": "npm-provenance-research/0.1"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # retry transient errors, report the last one
            err = e
    raise err


def summarize(pkg, downloads):
    d = fetch(pkg)
    times = d.get("time", {})
    versions = []
    for ver, v in d.get("versions", {}).items():
        user = v.get("_npmUser") or {}
        scripts = v.get("scripts") or {}
        versions.append({
            "v": ver,
            "t": times.get(ver),
            "att": bool((v.get("dist") or {}).get("attestations")),
            "tp": bool(user.get("trustedPublisher")),
            "staged": bool(user.get("approver")),  # staged publish, approved with 2FA
            "user": user.get("name"),
            "install": sorted(h for h in INSTALL_HOOKS if h in scripts),
            "deprecated": bool(v.get("deprecated")),
        })
    versions.sort(key=lambda x: x["t"] or "")
    return {"name": pkg, "downloads": downloads, "latest": (d.get("dist-tags") or {}).get("latest"),
            "repo": (d.get("repository") or {}).get("url") if isinstance(d.get("repository"), dict) else d.get("repository"),
            "versions": versions}


def main():
    top = json.load(open("data/top1000.json"))
    out, errors = [], []

    def work(p):
        try:
            return summarize(p["name"], p["downloads"])
        except Exception as e:
            errors.append((p["name"], repr(e)))

    with ThreadPoolExecutor(12) as ex:
        for i, r in enumerate(ex.map(work, top), 1):
            if r:
                out.append(r)
            if i % 100 == 0:
                print(i, "done", file=sys.stderr)
    json.dump(out, open("data/data.json", "w"))
    print(len(out), "packages, errors:", errors)


if __name__ == "__main__":
    main()
