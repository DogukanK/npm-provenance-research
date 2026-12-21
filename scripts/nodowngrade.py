"""Approximate pnpm trustPolicy=no-downgrade over each package's history:
a version is blocked if its trust level is below the best level of any earlier-published version.
Levels as pnpm 11.29.1 ranks them: staged publish (registry field _npmUser.approver), trusted publisher
(counts only when the version also has provenance), provenance, none.
Checked against pnpm 11.29.1 on twelve cases, see reproduce-pnpm.sh.
shortcut: ignores trustPolicyIgnoreAfter/Exclude; matches pnpm on those cases, not proven identical."""
import json, collections
level = lambda v: 3 if v.get("staged") else 2 if v["tp"] and v["att"] else 1 if v["att"] else 0
def blocked(versions):
    best, out = 0, []
    # pnpm 11.29.1 let rxjs@7.8.2 through although 8.0.0-alpha had provenance: prereleases don't set the bar
    for v in sorted((v for v in versions if v["t"] and "-" not in v["v"]), key=lambda v: v["t"]):
        if level(v) < best:
            out.append(v)
        best = max(best, level(v))
    return out
_t = [{"t": "1", "tp": 0, "att": 1, "v": "a"}, {"t": "2", "tp": 1, "att": 1, "v": "b"}, {"t": "3", "tp": 0, "att": 1, "v": "c"}, {"t": "4", "tp": 0, "att": 0, "v": "d"}]
assert [v["v"] for v in blocked(_t)] == ["c", "d"]
# a trusted publisher without provenance does not set the bar; a staged publish sets it above everything
_t = [{"t": "1", "tp": 1, "att": 0, "v": "a"}, {"t": "2", "tp": 0, "att": 0, "v": "b"}, {"t": "3", "tp": 0, "att": 0, "staged": 1, "v": "c"}, {"t": "4", "tp": 1, "att": 1, "v": "d"}]
assert [v["v"] for v in blocked(_t)] == ["d"]
data = json.load(open("data/data.json"))
stable = lambda v: "-" not in v["v"]
res = {}
for p in data:
    b = [v for v in blocked(p["versions"]) if stable(v)]
    if b:
        res[p["name"]] = [v["v"] for v in b]
latest_blocked = [p["name"] for p in data if p["latest"] in res.get(p["name"], [])]
since = lambda d: {n: [v for v in vs if next(x for x in next(q for q in data if q["name"] == n)["versions"] if x["v"] == v)["t"] >= d] for n, vs in res.items()}
recent = {n: vs for n, vs in since("2025-12-16").items() if vs}
summary = {"packages_with_blocked_stable": len(res), "blocked_stable_versions": sum(map(len, res.values())),
           "latest_version_blocked": latest_blocked,
           "last_12_months": {"packages": len(recent), "versions": sum(map(len, recent.values())), "names": sorted(recent)}}
json.dump({"summary": summary, "blocked": res}, open("data/nodowngrade.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
