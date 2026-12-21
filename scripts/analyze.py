"""Analyze data/data.json written by collect.py and print the findings as JSON."""
import json, collections

BOT = "GitHub Actions"
# Packages hit in the Sept 2025 phishing compromise (qix) that sit in the top list.
QIX = ["chalk", "debug", "ansi-styles", "strip-ansi", "supports-color", "wrap-ansi", "ansi-regex",
       "color-convert", "color-name", "slice-ansi", "is-arrayish", "error-ex", "simple-swizzle",
       "has-ansi", "supports-hyperlinks", "chalk-template", "backslash", "color-string", "color"]


def stable(v):
    return "-" not in v["v"]


def downgrades(versions, only_stable=False):
    """Versions published after the first provenance-bearing one, without provenance."""
    vs = [v for v in versions if v["t"] and (stable(v) or not only_stable)]
    first = next((v["t"] for v in vs if v["att"]), None)
    return [] if first is None else [v for v in vs if v["t"] > first and not v["att"]]


# self-check of the core rule
_vs = [{"v": "1.0.0", "t": "1", "att": False}, {"v": "1.1.0", "t": "2", "att": True},
       {"v": "1.2.0-rc", "t": "3", "att": False}, {"v": "1.2.0", "t": "4", "att": False}]
assert [v["v"] for v in downgrades(_vs)] == ["1.2.0-rc", "1.2.0"]
assert [v["v"] for v in downgrades(_vs, only_stable=True)] == ["1.2.0"]
assert downgrades(_vs[:1]) == []


def main():
    data = json.load(open("data/data.json"))
    n = len(data)
    total_dl = sum(p["downloads"] or 0 for p in data)
    pct = lambda k: round(100 * k / n, 1)
    dl_pct = lambda ps: round(100 * sum(p["downloads"] or 0 for p in ps) / total_dl, 1)
    latest = {p["name"]: next((v for v in p["versions"] if v["v"] == p["latest"]), None) for p in data}

    latest_att = [p for p in data if latest[p["name"]] and latest[p["name"]]["att"]]
    latest_tp = [p for p in data if latest[p["name"]] and latest[p["name"]]["tp"]]
    ever_att = [p for p in data if any(v["att"] for v in p["versions"])]
    dg_any = [p for p in data if downgrades(p["versions"])]
    dg_stable = [p for p in data if downgrades(p["versions"], True)]
    # latest stable release itself lacks provenance although an earlier release had it
    dg_latest = [p for p in data if latest[p["name"]] and not latest[p["name"]]["att"]
                 and p in ever_att and latest[p["name"]] in downgrades(p["versions"])]
    # downgrade versions published by a human account (not the CI OIDC identity)
    dg_human = [p for p in dg_stable if any(v["user"] != BOT for v in downgrades(p["versions"], True))]
    # trusted publishing adopted, yet a non-TP stable release came later: token path was still in use
    tp_then_token = []
    for p in data:
        vs = [v for v in p["versions"] if v["t"] and stable(v)]
        first_tp = next((v["t"] for v in vs if v["tp"]), None)
        if first_tp and any(v["t"] > first_tp and not v["tp"] for v in vs):
            tp_then_token.append(p)
    install = [p for p in data if latest[p["name"]] and latest[p["name"]]["install"]]
    hooks = collections.Counter(h for p in install for h in latest[p["name"]]["install"])

    res = {
        "packages": n,
        "latest_with_provenance": [len(latest_att), pct(len(latest_att)), dl_pct(latest_att)],
        "latest_via_trusted_publishing": [len(latest_tp), pct(len(latest_tp)), dl_pct(latest_tp)],
        "ever_had_provenance": [len(ever_att), pct(len(ever_att))],
        "downgrade_any_version": [len(dg_any), pct(len(dg_any))],
        "downgrade_stable": [len(dg_stable), pct(len(dg_stable))],
        "downgrade_stable_share_of_ever_att": round(100 * len(dg_stable) / max(len(ever_att), 1), 1),
        "downgrade_stable_by_human_account": len(dg_human),
        "latest_is_downgrade": [len(dg_latest), [p["name"] for p in dg_latest][:40]],
        "trusted_publishing_then_token_release": [len(tp_then_token), [p["name"] for p in tp_then_token][:40]],
        "latest_with_install_hooks": [len(install), pct(len(install)), dict(hooks),
                                      [(p["name"], latest[p["name"]]["install"]) for p in install]],
        "qix_packages_now": {q: (lambda l: l and {"v": l["v"], "att": l["att"], "tp": l["tp"]})(latest.get(q))
                             for q in QIX if q in latest},
        "top20": [(p["name"], bool(latest[p["name"]] and latest[p["name"]]["att"]),
                   bool(latest[p["name"]] and latest[p["name"]]["tp"]))
                  for p in sorted(data, key=lambda p: -(p["downloads"] or 0))[:20]],
    }
    print(json.dumps(res, indent=1))
    json.dump(res, open("data/results.json", "w"), indent=1)


if __name__ == "__main__":
    main()
