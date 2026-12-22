"""Draws every live graphic on the profile README. Standard library only.

  python scripts/build.py            fetch from the GitHub API (needs GITHUB_TOKEN)
  python scripts/build.py data.json  draw from a saved data file
"""
import datetime as dt, html, json, math, os, pathlib, re, sys, urllib.request

USER = "Shreesh-22"
HIDDEN = {USER, "MonsterMunch"}  # repositories left out of the languages and recent commits
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
G = json.loads((OUT / "src/glyphs.json").read_text())

THEMES = {
    "dark": dict(panel="#0c1d29", edge="#1f3f51", text="#eef6f4", muted="#9fbac0", accent="#45bfae", star="#ffc24b",
                 track="#17323f", flat="#142c39", ramp=["#1d6672", "#2a9d8f", "#ef9f45", "#f5752f"],
                 sky=["#07131f", "#17475f"], hills=["#1c5468", "#174354", "#0f3029"], pine="#0a231f", orb="#fdf0cf", fleck="#d5ecef"),
    "light": dict(panel="#f7fbfa", edge="#cde1de", text="#12303b", muted="#4c6a72", accent="#13756c", star="#e8a01c",
                  track="#dcebe8", flat="#d5e6e3", ramp=["#93d0c8", "#3fa99c", "#f2a24e", "#e0621a"],
                  sky=["#bfe4ef", "#fdeccd"], hills=["#a5d3d3", "#7dbdb5", "#4f9a80"], pine="#2f7561", orb="#ffc65c", fleck="#ffffff"),
}
FOX = {"O": "#f58233", "o": "#cf5f1f", "W": "#fff4e2", "K": "#2b1530", "V": "#1fa897", "v": "#147a6e"}

# ---------- content that is written by hand ----------
LINES = ["Computer science at UTSA, class of 2028", "Studying how people learn how AI works",
         "AI, software and product, start to finish", "6+ hackathons and counting"]
TIMELINE = [("Fall 2026", "Critical IT Initiatives Intern", "The University of Texas System", 0),
            ("Now", "Undergraduate researcher", "Educational AI", 1),
            ("Jan 2027", "Break Through Tech AI", "January 2027 cohort", 2),
            ("Summer 2027", "Land Systems Technology Intern", "Hilcorp", 2),
            ("Spring 2028", "Computer Science graduate", "UTSA Honors College", 2)]
TOOLS = [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("openjdk", "Java"),
         ("react", "React"), ("nextdotjs", "Next.js"), ("fastapi", "FastAPI"), ("supabase", "Supabase"),
         ("postgresql", "Postgres"), ("pytorch", "PyTorch"), ("scikitlearn", "scikit-learn"), ("opencv", "OpenCV"),
         ("threedotjs", "Three.js"), ("docker", "Docker"), ("vercel", "Vercel"), ("figma", "Figma")]

# ---------- drawing helpers ----------
def width(s, size, font="body"):
    return sum(G["fonts"][font].get(c, [500])[0] for c in s) * size / 1000

def text(s, x, y, size, fill, font="body", anchor="start", extra=""):
    """Text as outlines, so it looks the same on every device."""
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, font)
    k, pen, out = size / 1000, 0, []
    for c in s:
        adv, d = G["fonts"][font].get(c, [500, ""])
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="{fill}" {extra}>{"".join(out)}</g>'

def sprite(rows, px):
    runs = {}
    for y, row in enumerate(rows):
        for m in re.finditer(r"([A-Za-z])\1*", row):
            runs.setdefault(m[1], []).append(f"M{m.start()*px:g} {y*px:g}h{len(m[0])*px:g}v{px:g}h-{len(m[0])*px:g}z")
    return "".join(f'<path fill="{FOX[c]}" d="{"".join(p)}"/>' for c, p in runs.items())

def star(cx, cy, r, fill, extra=""):
    """A chunky pixel spark."""
    u = r / 2.5
    rows = [(-2.5, -.5, 1), (-1.5, -1.5, 3), (-.5, -2.5, 5), (.5, -1.5, 3), (1.5, -.5, 1)]
    d = "".join(f"M{cx+x*u:.1f} {cy+y*u:.1f}h{n*u:.1f}v{u:.1f}h-{n*u:.1f}z" for y, x, n in rows)
    return f'<path {extra} fill="{fill}" d="{d}"/>'

def doc(w, h, label, body, css=""):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{html.escape(label)}"><title>{html.escape(label)}</title><style>{css}</style>{body}</svg>')

def panel(w, h, t, title):
    return (f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="16" fill="{t["panel"]}" stroke="{t["edge"]}" '
            f'stroke-width="1.5"/>' + text(title, 24, 45, 34, t["text"], "pixel"))

# ---------- the fox ----------
RUN_BODY = """
...................K...K....
...................OK..OK...
..................OOOOOOO...
..WWW.............OOOOOOOO..
.WWWWW............OOOOKOOO..
.WWWOOO...........OOOOKOOWWK
..WOOOOO..........OOWWWWWWW.
..OOOOOOO.OOOOOOOVVVWWWWW...
...OOOOOOOOOOOOOOVVVVWW.....
....OOOOOOOOOOOOOOVVWW......
......ooOOOOOOOOOOOWWO......
........OOOOOOOOOOOWOO......
........ooOWWWWWWOOOO.......
""".split()
LEGS = ["""
......OOo............oOO....
.....OO................OO...
....KK..................KK..
""", """
........OOo.......oOO.......
........OO.........OO.......
........KK.........KK.......
""", """
.........OOo....oOO.........
...........OO..OO...........
...........KK..KK...........
"""]
RUN = [[r.replace('K', 'o') for r in RUN_BODY[:2]] + RUN_BODY[2:] + [r.replace('K', 'o') for r in l.split()] for l in LEGS]
SIT = """
...oo.........oo........
...oOO.......OOo........
...OOOO.....OOOO........
...OOOOOOOOOOOOO........
..OOOOOOOOOOOOOOO.......
..OOOOOOOOOOOOOOO.......
..OOOKKOOOOOKKOOO.......
..OOOKKOOOOOKKOOO.......
..WWWWOOOOOOOWWWW.......
..WWWWWWKKKWWWWWW.......
...WWWWWWKWWWWWW........
....WWWWWWWWWWW.........
...VVVVVVVVVVVVV........
...VVVVVVVVVVVVV........
...OOvvWWWWWWOOO........
..OOOOWWWWWWWOOOO.......
..OOOOWWWWWWWOOOO.......
..OOOOOWWWWWOOOOOO......
..OOOOOWWWWWOOOOOO......
..OOOOOOWWWOOOOOOO......
..oOOOOOOOOOOOOOOo......
..ooKKKOOoOOKKKooo......
""".split()
TAIL = """
......................
.................WWW....
................WWWWW...
................WWWWWW..
................OWWWOO..
.................OOOOO..
.................OOOOO..
................OOOOOO..
...............OOOOOO...
..............OOOOOO....
.............ooooo......
""".split()

# ---------- pictures ----------
def header(t):
    W, H = 840, 340
    css = ("@keyframes drift{to{transform:translateX(-420px)}}"
           "@keyframes cloud{to{transform:translateX(-840px)}}@keyframes twinkle{50%{opacity:.15}}@keyframes blink{0%,94%,100%{opacity:0}95%,99%{opacity:1}}"
           "@keyframes tail{50%{transform:rotate(9deg)}}"
           "@keyframes line{0%{opacity:0;transform:translateY(10px)}3%,22%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-10px)}}"
           ".tw{animation:twinkle 4s infinite}.tail{animation:tail 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:0 100%}"
           ".ln{opacity:0;animation:line 16s infinite}.l0{opacity:1}"
           "@media (prefers-reduced-motion:reduce){.lid{opacity:0}}")
    b = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath><linearGradient id="s" x2="0" y2="1">'
         f'<stop stop-color="{t["sky"][0]}"/><stop offset="1" stop-color="{t["sky"][1]}"/></linearGradient></defs>'
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#s)"/>']
    for i in range(26):
        x, y, s = (i * 197 + 31) % 820, (i * 71 + 13) % 205, 3 + (i % 3 == 0) * 2
        b.append(f'<rect class="tw" style="animation-delay:-{i*.37%4:.2f}s" x="{x}" y="{y}" width="{s}" height="{s}" fill="{t["fleck"]}" opacity=".6"/>')
    U = 10
    orb = "".join(f"M{752-n*5} {68+k*U-45}h{n*U}v{U}h-{n*U}z" for k, n in enumerate([3, 5, 7, 9, 9, 9, 7, 5, 3]))
    b.append(f'<path fill="{t["orb"]}" d="{orb}"/>')
    for x, y, n, dur in ((60, 34, 1, 70), (520, 196, 0, 95)):
        c = "".join(f"M{x+o+a*U} {y+k*U}h{w*U}v{U}h-{w*U}z" for o in (0, 840) for k, (a, w) in enumerate([(3, 4), (1, 9), (0, 12)]))
        b.append(f'<path fill="{t["fleck"]}" opacity=".22" d="{c}" style="animation:cloud {dur}s linear infinite"/>')
    def ridge(base, amp, phase, fill, dur):
        d = f"M0 {H}"
        for x in range(0, 1280, U):
            a = x / 420 * 2 * math.pi
            y = base - amp * (abs(math.sin(a + phase)) + .5 * math.sin(3 * a + phase) + .5)
            d += f"V{round(y/U)*U}h{U}"
        return f'<path d="{d}V{H}z" fill="{fill}" style="animation:drift {dur}s linear infinite"/>'
    b.append(ridge(290, 34, 0, t["hills"][0], 90))
    b.append(ridge(306, 22, 1.3, t["hills"][1], 60))
    def pine(x, y, k):
        rows = [1, 3, 3, 5, 3, 5, 7]
        return "".join(f"M{x-n*k/2:g} {y+i*k:g}h{n*k:g}v{k:g}h-{n*k:g}z" for i, n in enumerate(rows)) + f"M{x-k/2:g} {y+7*k:g}h{k:g}v{k*3:g}h-{k:g}z"
    b.append(f'<path fill="{t["pine"]}" d="' + "".join(pine(x, 298 - 8 * k, k) for x, k in
             ((40, 7), (92, 5), (150, 6), (236, 5), (330, 6), (384, 4), (470, 5), (560, 7), (606, 4), (806, 6))) + '"/>')
    b.append(f'<path fill="{t["hills"][2]}" d="M0 {H}V300h120v-10h170v10h210v-10H{W}V{H}z"/>')
    b.append(f'<g transform="translate(640 145)"><g class="tail" style="transform-origin:15% 100%" >{sprite(["."]*10 + TAIL, 6.6)}</g>{sprite(SIT, 6.6)}'
             f'<g class="lid" style="animation:blink 5s infinite" opacity="0"><path fill="{FOX["O"]}" d="M33 39.6h13.2v9.9H33zM79.2 39.6h13.2v9.9H79.2z"/></g></g>')
    b.append(text("Shreeshkumar", 44, 100, 104, t["text"], "pixel") + text("Lillyprabhu", 44, 168, 104, t["accent"], "pixel"))
    for i, l in enumerate(LINES):
        b.append(f'<g class="ln l{i}" style="animation-delay:{i*4-.5}s">' + text(l, 46, 214, 26, t["text"]) + "</g>")
    return doc(W, H, "Shreeshkumar Lillyprabhu. " + ". ".join(LINES), "".join(b) + "</g>", css)

def shade(c, k):
    return "#" + "".join(f"{max(0, min(255, int(int(c[i:i+2], 16) * k))):02x}" for i in (1, 3, 5))

def skyline(t, days):
    """Contribution calendar as a 3D city; the fox runs past it and jumps for stars over the biggest weeks."""
    W, H, T, X0, Y0, SX, DX, DY = 840, 320, 18, 76, 158, 13.8, -6, 9
    first = dt.date.fromisoformat(days[0][0])
    lead = (first.weekday() + 1) % 7
    cells = [((i + lead) // 7, (i + lead) % 7, d, c) for i, (d, c) in enumerate(days)]
    weeks = cells[-1][0] + 1
    SX = min(SX, 742 / weeks)
    top = max(c for *_, c in cells) or 1
    total, best = sum(c for *_, c in cells), max(cells, key=lambda c: c[3])
    b = [panel(W, H, t, f"{total:,} contributions this past year")]
    nice = lambda d: f"{dt.date.fromisoformat(d):%b} {int(d[-2:])}"
    b.append(text(f"Busiest day: {nice(best[2])}, {best[3]} contributions", 25, 70, 17, t["muted"]))
    def bar(w, d, c, colour):
        x, y = X0 + w * SX + d * DX, Y0 + d * DY
        h = 2 if not c else 5 + 82 * math.sqrt(c / top)
        bw, dx, dy = SX - 2.4, DX * .82, DY * .82
        p = f"M{x:.1f} {y-h:.1f}h{bw:.1f}l{dx:.1f} {dy:.1f}h-{bw:.1f}z"
        out = f'<path d="{p}" fill="{shade(colour, 1.12)}"/>'
        fx, fy = x + dx, y + dy
        out += f'<path d="M{fx:.1f} {fy-h:.1f}h{bw:.1f}v{h:.1f}h-{bw:.1f}z" fill="{shade(colour, .84)}"/>'
        out += f'<path d="M{x+bw:.1f} {y-h:.1f}v{h:.1f}l{dx:.1f} {dy:.1f}v-{h:.1f}z" fill="{shade(colour, .62)}"/>'
        return out, p
    level = lambda c: t["flat"] if not c else t["ramp"][min(3, int(4 * math.sqrt(c / top) * .999))]
    span, start = W + 180, -90
    when = lambda x: (x - start) / span
    lane = lambda w: X0 + w * SX + 6 * DX + SX / 2
    css, byweek = "", {}
    for w, d, date, c in cells:
        byweek[w] = byweek.get(w, 0) + c
    order = sorted(cells, key=lambda c: (c[1], c[0]))
    glow = {}
    for w, d, date, c in order:
        solid, lid = bar(w, d, c, level(c))
        b.append(solid)
        if c:
            glow.setdefault(w, []).append(lid)
    for w, lids in glow.items():
        k = when(lane(w)) * 100
        css += f"@keyframes g{w}{{0%,{k-1:.1f}%{{opacity:0}}{k+.6:.1f}%{{opacity:1}}{k+7:.1f}%,100%{{opacity:0}}}}"
        b.append(f'<path d="{"".join(lids)}" fill="{t["star"]}" opacity="0" style="animation:g{w} {T}s linear -6s infinite"/>')
    seen = None
    for w, d, date, c in cells:
        m = date[5:7]
        if d == 0 and m != seen:
            if seen is not None and w < weeks - 1:
                b.append(text(f"{dt.date.fromisoformat(date):%b}", X0 + w * SX + 6 * DX, 238, 14, t["muted"]))
            seen = m
    # lane
    b.append(f'<path d="M24 303H816" stroke="{t["track"]}" stroke-width="4" stroke-dasharray="4 8"/>')
    jumps = []
    for w in sorted(byweek, key=byweek.get, reverse=True):
        if byweek[w] and all(abs(w - j) >= 7 for j in jumps) and lane(w) < 800:
            jumps.append(w)
        if len(jumps) == 5:
            break
    hop = {0: 0, 100: 0}
    for w in jumps:
        k = when(lane(w)) * 100
        for off, y in ((-2.6, 0), (-1.8, -17), (-.9, -27), (0, -30), (.9, -27), (1.8, -17), (2.6, 0)):
            hop[round(k + off, 2)] = y
        css += f"@keyframes s{w}{{0%,{k-.1:.1f}%{{opacity:1;transform:none}}{k+1.6:.1f}%,97%{{opacity:0;transform:translateY(-26px)}}100%{{opacity:1}}}}"
        b.append(f'<g style="animation:s{w} {T}s linear -6s infinite">' + star(round(lane(w) + 16, 1), 264, 9, t["star"]) + "</g>")
    css += "@keyframes hop{" + "".join(f"{k}%{{transform:translateY({y}px)}}" for k, y in sorted(hop.items())) + "}"
    css += f"@keyframes run{{from{{transform:translateX({start}px)}}to{{transform:translateX({start+span}px)}}}}"
    css += "@keyframes step{0%,33%{opacity:1}33.4%,100%{opacity:0}}@media (prefers-reduced-motion:reduce){.fox{transform:translateX(640px)}.f1,.f2{opacity:0}}"
    px = 2.6
    frames = "".join(f'<g class="f{i}" opacity="{int(i==0)}" style="animation:step .42s {(i-3)*.14:.2f}s infinite">{sprite(r, px)}</g>' for i, r in enumerate(RUN))
    b.append(f'<g class="fox" style="animation:run {T}s linear -6s infinite"><g style="animation:hop {T}s linear -6s infinite">'
             f'<g transform="translate(-36 {301-16*px:.1f})">{frames}</g></g></g>')
    return doc(W, H, f"{total} contributions in the past year, drawn as a 3D skyline with a pixel fox running past. Busiest day {best[2]} with {best[3]}.",
               "".join(b), css)

def stats(t, days):
    W, H = 410, 300
    counts = [c for _, c in days]
    run = longest = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    last30, active = sum(counts[-30:]), sum(1 for c in counts if c)
    b = [panel(W, H, t, "By the numbers")]
    for i, (n, l) in enumerate([(sum(counts), "contributions, past year"), (last30, "in the last 30 days"),
                                (active, "active days"), (longest, "days, longest streak")]):
        x, y = 24 + (i % 2) * 190, 124 + (i // 2) * 104
        b.append(text(f"{n:,}", x, y, 76, [t["accent"], t["ramp"][3]][i in (1, 2)], "pixel") + text(l, x + 1, y + 26, 15, t["muted"]))
    return doc(W, H, f"{sum(counts)} contributions in the past year, {last30} in the last 30 days, {active} active days, longest streak {longest} days", "".join(b))

def languages(t, langs):
    W, H = 410, 300
    total = sum(langs.values()) or 1
    rows = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    b = [panel(W, H, t, "Languages") + text("public repos", 386, 43, 15, t["muted"], anchor="end")]
    css = "@keyframes grow{from{transform:scaleX(.35)}}.bar{animation:grow 1.1s cubic-bezier(.2,.8,.2,1)}"
    for i, (n, v) in enumerate(rows):
        y, share = 88 + i * 42, v / total
        b.append(text(n, 24, y, 17, t["text"]) + text(f"{share*100:.0f}%", 386, y, 17, t["muted"], anchor="end"))
        b.append(f'<rect x="24" y="{y+8}" width="362" height="8" fill="{t["track"]}"/>'
                 f'<rect class="bar" style="transform-origin:24px 0;animation-delay:{i*.08:.2f}s" x="24" y="{y+8}" width="{max(4, 362*v/rows[0][1]):.0f}" height="8" fill="{t["ramp"][3] if i == 0 else t["accent"]}"/>')
    return doc(W, H, "Languages in public repositories: " + ", ".join(f"{n} {v/total*100:.0f}%" for n, v in rows), "".join(b), css)

def timeline(t):
    W, H = 410, 420
    b = [panel(W, H, t, "Timeline"), f'<path d="M36 82V{82+4*64}" stroke="{t["track"]}" stroke-width="4"/>']
    css = "@keyframes pulse{50%{transform:scale(1.35)}}.now{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    for i, (when, what, where, state) in enumerate(TIMELINE):
        y = 82 + i * 64
        if state == 1:
            b.append(star(36, y, 13, t["star"], 'class="now"'))
        else:
            b.append(f'<rect x="29" y="{y-7}" width="14" height="14" fill="{t["accent"] if state == 0 else t["panel"]}" stroke="{t["accent"]}" stroke-width="3"/>')
        b.append(text(what, 60, y + 3, 18, t["text"]) + text(f"{when} · {where}", 60, y + 23, 14.5, t["muted"]))
    b.append(text("Achiever · Competition · Activator · Strategic · Learner", 24, 401, 13.6, t["accent"]))
    return doc(W, H, "Timeline: " + "; ".join(f"{a}, {b_}, {c}" for a, b_, c, _ in TIMELINE) + ". CliftonStrengths: Achiever, Competition, Activator, Strategic, Learner", "".join(b), css)

def toolbox(t):
    W, H = 410, 420
    b = [panel(W, H, t, "Toolbox")]
    for i, (icon, name) in enumerate(TOOLS):
        x, y = 24 + (i % 4) * 92, 68 + (i // 4) * 85
        b.append(f'<rect x="{x+15}" y="{y}" width="56" height="50" rx="10" fill="{t["track"]}"/>'
                 f'<path transform="translate({x+29} {y+11}) scale(1.167)" fill="{t["text"]}" d="{G["icons"][icon]}"/>'
                 + text(name, x + 43, y + 69, 14, t["muted"], anchor="middle"))
    return doc(W, H, "Tools: " + ", ".join(n for _, n in TOOLS), "".join(b))

# ---------- data ----------
QUERY = """query($u:String!,$recent:DateTime!){user(login:$u){
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 recent:contributionsCollection(from:$recent){commitContributionsByRepository(maxRepositories:20){
  repository{nameWithOwner url isPrivate} contributions(first:1,orderBy:{field:OCCURRED_AT,direction:DESC}){totalCount nodes{occurredAt}}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{name languages(first:12){edges{size node{name}}}}}}}"""

def fetch():
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": USER, "recent": since}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors") or not res.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {res.get('errors')}")
    u, langs = res["data"]["user"], {}
    for r in u["repositories"]["nodes"]:
        if r["name"] not in HIDDEN:
            for e in r["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    recent = [dict(repo=c["repository"]["nameWithOwner"], url=c["repository"]["url"], commits=c["contributions"]["totalCount"],
                   last=c["contributions"]["nodes"][0]["occurredAt"][:10])
              for c in u["recent"]["commitContributionsByRepository"]
              if not c["repository"]["isPrivate"] and c["contributions"]["nodes"] and c["repository"]["nameWithOwner"].split("/")[1] not in HIDDEN]
    days = [[d["date"], d["contributionCount"]] for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return dict(days=days, languages=langs, recent=recent)

def main():
    data = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else fetch()
    for name, t in THEMES.items():
        for pic, svg in dict(header=header(t), skyline=skyline(t, data["days"]), stats=stats(t, data["days"]),
                             languages=languages(t, data["languages"]), timeline=timeline(t), toolbox=toolbox(t)).items():
            (OUT / f"{pic}-{name}.svg").write_text(svg, encoding="utf-8")
    rows = sorted(data["recent"], key=lambda r: r["last"], reverse=True)[:4]
    if rows:
        lines = [f'- [{r["repo"]}]({r["url"]}): {r["commits"]} commit{"s" * (r["commits"] != 1)}, latest '
                 f'{dt.date.fromisoformat(r["last"]):%b} {int(r["last"][-2:])}' for r in rows]
        readme = ROOT / "README.md"
        s = readme.read_text(encoding="utf-8")
        s = re.sub(r"(<!-- recent:start -->\n).*?(<!-- recent:end -->)", lambda m: m[1] + "\n".join(lines) + "\n" + m[2], s, flags=re.S)
        readme.write_text(s, encoding="utf-8")

if __name__ == "__main__":
    main()
