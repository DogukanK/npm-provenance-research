"""Write docs/chart.svg and the results table in README.md from data/tp_then_token.json."""
import json, re

rows = sorted(json.load(open("data/tp_then_token.json")), key=lambda r: (-len(r["token"]), r["name"]))
assert rows and all(r["token"] for r in rows)

# README table, between the two markers
def cell(r, att):
    return ", ".join(x["v"] for x in r["token"] if x["att"] == att) or "-"
def when(r):
    d = sorted(x["t"] for x in r["token"])
    return d[0] if d[0] == d[-1] else f"{d[0]} to {d[-1]}"
table = ["| Package | First trusted publishing release | Later, provenance only | Later, no trust evidence | Published | Older-major patches |",
         "|---|---|---|---|---|---|"]
for r in rows:
    table.append(f'| {r["name"]} | {r["first_tp"][0]} ({r["first_tp"][1]}) | {cell(r, True)} | {cell(r, False)} | {when(r)} | '
                 f'{sum(x["backport"] for x in r["token"])} of {len(r["token"])} |')
readme = open("README.md").read()
new, n = re.subn(r"(<!-- table:start -->\n).*?(<!-- table:end -->)", lambda m: m[1] + "\n".join(table) + "\n" + m[2], readme, flags=re.S)
assert n == 1, "README.md needs the table:start / table:end markers"
open("README.md", "w").write(new)

# chart.svg: one stacked bar per package, older-major patches vs the rest
W, LEFT, RIGHT, TOP, ROW, BAR = 760, 215, 40, 64, 24, 14
top = max(len(r["token"]) for r in rows)
unit = (W - LEFT - RIGHT) / top
H = TOP + ROW * len(rows) + 12
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="Releases published without trusted publishing after the package adopted it, per package">',
       "<style>text{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;fill:#191919}.dim{fill:#666666}"
       ".a{fill:#257de0}.b{fill:#f47230}"
       "@media(prefers-color-scheme:dark){text{fill:#efefef}.dim{fill:#9c9c9c}.a{fill:#338ced}.b{fill:#e76624}}</style>",
       f'<text x="0" y="16" style="font-weight:600;font-size:13px">Releases without trusted publishing, after the package adopted it</text>',
       f'<rect class="a" x="0" y="30" width="12" height="12" rx="2"/><text class="dim" x="18" y="40">patch to an older major</text>',
       f'<rect class="b" x="200" y="30" width="12" height="12" rx="2"/><text class="dim" x="218" y="40">current or newer line</text>']
for i, r in enumerate(rows):
    y = TOP + i * ROW
    bp = sum(x["backport"] for x in r["token"]); rest = len(r["token"]) - bp
    out.append(f'<text class="dim" x="{LEFT - 10}" y="{y + 11}" text-anchor="end">{r["name"]}</text>')
    x = LEFT
    for cls, n_ in (("a", bp), ("b", rest)):
        if n_:
            w = n_ * unit - 2  # 2px gap between segments
            out.append(f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{BAR}" rx="2"/>')
            x += n_ * unit
    out.append(f'<text x="{x + 4:.1f}" y="{y + 11}">{len(r["token"])}</text>')
out.append("</svg>")
open("docs/chart.svg", "w").write("\n".join(out) + "\n")
print(len(rows), "packages,", sum(len(r["token"]) for r in rows), "releases,", sum(x["backport"] for r in rows for x in r["token"]), "older-major patches")
