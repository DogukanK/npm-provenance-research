"""List packages that adopted trusted publishing and later shipped a stable non-TP release."""
import json
data = json.load(open("data/data.json"))
major = lambda v: v.split(".")[0]
out = []
for p in data:
    vs = sorted([v for v in p["versions"] if v["t"] and "-" not in v["v"]], key=lambda v: v["t"])
    first_tp = next((v for v in vs if v["tp"]), None)
    if not first_tp:
        continue
    later = [v for v in vs if v["t"] > first_tp["t"] and not v["tp"]]
    if not later:
        continue
    top_major_then = lambda t: max(int(major(v["v"])) for v in vs if v["t"] <= t and major(v["v"]).isdigit())
    rows = [{"v": v["v"], "t": v["t"][:10], "user": v["user"], "att": v["att"],
             "backport": major(v["v"]).isdigit() and int(major(v["v"])) < top_major_then(v["t"])} for v in later]
    out.append({"name": p["name"], "dl": p["downloads"], "first_tp": [first_tp["v"], first_tp["t"][:10]], "token": rows})
out.sort(key=lambda r: -(r["dl"] or 0))
json.dump(out, open("data/tp_then_token.json", "w"), indent=1)
print(len(out), sum(len(r["token"]) for r in out), sum(x["backport"] for r in out for x in r["token"]))
for r in out:
    print(f'{r["name"]:22} first_tp={r["first_tp"]} ->', ", ".join(f'{x["v"]}({x["t"]},{"bp" if x["backport"] else "MAIN"},{"att" if x["att"] else "-"},{x["user"]})' for x in r["token"]))
