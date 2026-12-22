"""Draws every live graphic on the profile README. Standard library only.

  python scripts/build.py            fetch from the GitHub API (needs GITHUB_TOKEN)
  python scripts/build.py data.json  draw from a saved data file
"""
import datetime as dt, html, json, math, os, pathlib, re, sys, urllib.request

USER = "Shreesh-22"
HIDDEN = {USER, "MonsterMunch"}  # repositories left out of recent commits
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
G = json.loads((OUT / "src/glyphs.json").read_text())
LOGOS = json.loads((OUT / "src/logos.json").read_text())  # each organization's own site icon

THEMES = {
    "dark": dict(panel="#0c1d29", edge="#1f3f51", text="#eef6f4", muted="#9fbac0", accent="#45bfae", star="#ffc24b",
                 track="#17323f", flat="#142c39", ramp=["#1d6672", "#2a9d8f", "#ef9f45", "#f5752f"],
                 sky=["#07131f", "#17475f"], hills=["#1c5468", "#174354", "#0f3029"], pine="#0a231f", orb="#fdf0cf", lot="#174035", road="#0a1a22", sign="#d9ebe6", fleck="#d5ecef"),
    "light": dict(panel="#f7fbfa", edge="#cde1de", text="#12303b", muted="#4c6a72", accent="#13756c", star="#e8a01c",
                  track="#dcebe8", flat="#d5e6e3", ramp=["#93d0c8", "#3fa99c", "#f2a24e", "#e0621a"],
                  sky=["#bfe4ef", "#fdeccd"], hills=["#a5d3d3", "#7dbdb5", "#4f9a80"], pine="#2f7561", orb="#ffc65c", lot="#66ab90", road="#3d5560", sign="#0f2f2a", fleck="#ffffff"),
}
FOX = {"O": "#f58233", "o": "#cf5f1f", "W": "#fff4e2", "K": "#2b1530", "V": "#1fa897", "v": "#147a6e",
       "G": "#f2b134", "Y": "#fff0bf", "D": "#a8571c", "T": "#1fa897"}
JOURNEY_H, ACH_H = 850, 424  # beside each other: achievements plus toolbox are as tall as the journey

# ---------- content that is written by hand ----------
LINES = ["Computer science at UTSA, class of 2028", "Studying how people learn how AI works",
         "AI, software and product, start to finish", "6+ hackathons and counting"]
# title, organization, dates as shown, first month, last month ("" = open-ended), logo
JOURNEY = [("Undergraduate Research Assistant", "UTSA", "May – Jul 2025", "2025-05", "2025-07", "utsa"),
           ("Software & Data Engineering Intern", "NeuralSeek", "Aug – Dec 2025", "2025-08", "2025-12", "neuralseek"),
           ("AI/ML Research Fellow", "AI4ALL Ignite", "Jun – Nov 2026", "2026-06", "2026-11", "ai4all"),
           ("Co-Founder & Developer", "LabOpen", "Since 2026", "", "", "labopen"),
           ("Critical IT Initiatives Intern", "Office of the CIO, UT System", "Oct – Dec 2026", "2026-10", "2026-12", "utsystem"),
           ("AI Fellow", "Break Through Tech AI", "Jan – Jun 2027", "2027-01", "2027-06", "btt"),
           ("Information Technology Intern", "Hilcorp", "May – Aug 2027", "2027-05", "2027-08", "hilcorp"),
           ("B.S. Computer Science", "UTSA Honors College, Data Science Track", "Minor in Business, expected May 2028", "2028-05", "2028-05", "utsa")]
ACHIEVEMENTS = [("trophy", "1st Place, Goldman Sachs Track", "HackRice 15", "goldmansachs"),
                ("trophy", "Overall 1st Place", "UTSA MLH Hackathon", "majorleaguehacking"),
                ("medal", "Best Use of ElevenLabs", "RowdyHacks XII", "elevenlabs"),
                ("badge", "Product Summit Fellow", "Capital One", "capitalone"),
                ("mic", "Selected Presenter", "AI4ALL Ignite Student Symposium", "ai4all")]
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
    """A pixel city: one lot per day, one building per active day, taller for busier days."""
    W, H, X0, Y0, DX, DY, TALL = 840, 372, 94, 206, -9, 12.5, 124
    nice = lambda d: f"{dt.date.fromisoformat(d):%b} {int(d[-2:])}"
    total, best = sum(c for _, c in days), max(days, key=lambda d: d[1])
    top = best[1] or 1
    lead = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    cells = [((i + lead) // 7, (i + lead) % 7, d, c) for i, (d, c) in enumerate(days)]
    last = cells[-1][0]
    # quiet months before the first active week are left out so the buildings can be bigger
    begin = max(0, min(min((w for w, _, _, c in cells if c), default=0) - 1, last - 25))
    cells = [(w - begin, d, date, c) for w, d, date, c in cells if w >= begin]
    weeks = last - begin + 1
    SX = 722 / weeks
    bw, dx, dy = SX - 4, DX * .8, DY * .8
    css = ("@keyframes rise{from{transform:scaleY(.25)}}@keyframes wave{0%,7%,100%{opacity:0}2.5%{opacity:.95}}"
           "@keyframes win{0%,62%,100%{opacity:1}66%,94%{opacity:.12}}@keyframes beacon{50%{opacity:.1}}"
           "@keyframes tw{50%{opacity:.15}}@keyframes east{to{transform:translateX(960px)}}@keyframes west{to{transform:translateX(-960px)}}"
           ".r{animation:rise 1.1s cubic-bezier(.2,1.3,.4,1) backwards}.b{animation:beacon 1.6s steps(2) infinite}"
           ".w{animation:win 7s steps(1) infinite}.g{animation:wave 9s linear infinite}.t{animation:tw 4s infinite}")
    b = [f'<defs><clipPath id="k"><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="15"/></clipPath><linearGradient id="n" x2="0" y2="1">'
         f'<stop stop-color="{t["sky"][0]}"/><stop offset=".62" stop-color="{t["sky"][1]}"/></linearGradient></defs>'
         f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="16" fill="{t["panel"]}" stroke="{t["edge"]}" stroke-width="1.5"/>'
         f'<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#n)"/>']
    for i in range(34):
        x, y, z = (i * 211 + 47) % 830, (i * 83 + 9) % 175, 2 + (i % 4 == 0) * 2
        b.append(f'<rect class="t" style="animation-delay:-{i*.53%4:.2f}s" x="{x}" y="{y}" width="{z}" height="{z}" fill="{t["fleck"]}" opacity=".7"/>')
    orb = "".join(f"M{540-n*5} {40+k*10}h{n*10}v10h-{n*10}z" for k, n in enumerate([3, 5, 7, 7, 7, 5, 3]))
    b.append(f'<path fill="{t["orb"]}" d="{orb}"/>')
    # far-off skyline, scenery only
    far = "".join(f"M{x} 230V{196 - (x*37//22 % 5)*9}h22V230z" for x in range(0, 840, 22))
    b.append(f'<path fill="{t["hills"][0]}" opacity=".55" d="{far}"/><path fill="{t["hills"][2]}" d="M0 206H{W}V{H}H0z"/>')
    b.append(text(f"{total:,} contributions this past year", 24, 45, 34, t["text"], "pixel"))
    b.append(text(f"Each building is a day. The tallest is {nice(best[0])}, with {best[1]}.", 25, 70, 17, t["text"]))
    level = lambda c: t["ramp"][min(3, int(4 * math.sqrt(c / top) * .999))]
    lots, roofs, tallest = [], {}, sorted((c for *_, c in cells), reverse=True)[:4][-1]
    for w, d, date, c in sorted(cells, key=lambda v: (v[1], v[0])):
        x, y = X0 + w * SX + d * DX, Y0 + d * DY
        lots.append(f"M{x:.1f} {y:.1f}h{bw:.1f}l{dx:.1f} {dy:.1f}h-{bw:.1f}z")
    b.append(f'<path fill="{t["lot"]}" d="{"".join(lots)}"/>')
    for w, d, date, c in sorted(cells, key=lambda v: (v[1], v[0])):
        if not c:
            continue
        x, y, h, k = X0 + w * SX + d * DX, Y0 + d * DY, 9 + (TALL - 9) * math.sqrt(c / top), level(c)
        fx, fy = x + dx, y + dy
        g = (f'<path d="M{x+bw:.1f} {y-h:.1f}v{h:.1f}l{dx:.1f} {dy:.1f}v-{h:.1f}z" fill="{shade(k, .55)}"/>'
             f'<path d="M{fx:.1f} {fy-h:.1f}h{bw:.1f}v{h:.1f}h-{bw:.1f}z" fill="{shade(k, .8)}"/>')
        roof = f"M{x:.1f} {y-h:.1f}h{bw:.1f}l{dx:.1f} {dy:.1f}h-{bw:.1f}z"
        g += f'<path d="{roof}" fill="{shade(k, 1.15)}"/>'
        on, off, blink = [], [], []
        cols = max(2, int((bw - 3) // 6))
        gap = (bw - cols * 3) / (cols + 1)
        for r in range(int((h - 5) // 8)):
            for q in range(cols):
                n = (w * 31 + d * 17 + r * 13 + q * 7 + w * r * 3 + q * d * 5) % 11
                pane = f"M{fx+gap+q*(3+gap):.1f} {fy-h+5+r*8:.1f}h3v4h-3z"
                (blink if n == 0 else on if n < 7 else off).append(pane)
        g += f'<path fill="{t["star"]}" d="{"".join(on)}"/><path fill="{shade(k, .5)}" d="{"".join(off + blink)}"/>'
        if blink:
            g += f'<path class="w" style="animation-delay:-{(w*1.7+d)%7:.1f}s" fill="{t["star"]}" d="{"".join(blink)}"/>'
        if c >= tallest:
            mx, my = x + bw / 2 + dx / 2, y - h + dy / 2
            g += (f'<path fill="{shade(k, .6)}" d="M{mx-1:.1f} {my-15:.1f}h2v15h-2z"/>'
                  f'<path class="b" fill="#ff5a4d" d="M{mx-2.5:.1f} {my-19:.1f}h5v5h-5z"/>')
        b.append(f'<g class="r" style="transform-origin:0 {fy:.0f}px;animation-delay:{w*.035:.2f}s">{g}</g>')
        roofs.setdefault(w, []).append(roof)
    for w, r in roofs.items():
        b.append(f'<path class="g" style="animation-delay:{1.6+w*.09:.2f}s" opacity="0" fill="{t["orb"]}" d="{"".join(r)}"/>')
    # street with traffic
    b.append(f'<path fill="{t["road"]}" d="M0 326H{W}v26H0z"/><path stroke="{t["star"]}" stroke-width="2" stroke-dasharray="12 12" opacity=".6" d="M0 339H{W}"/>')
    for x, y, way, dur, paint in ((-60, 329, "east", 13, t["ramp"][3]), (-60, 329, "east", 21, t["ramp"][1]),
                                  (880, 342, "west", 16, t["star"]), (880, 342, "west", 25, "#e8eef0")):
        lamp = x + 22 if way == "east" else x - 2
        b.append(f'<g style="animation:{way} {dur}s linear -{dur*(.2 + dur%4*.17):.1f}s infinite"><path fill="{paint}" d="M{x+4} {y}h12v3h6v5h-22v-5h4z"/>'
                 f'<path fill="#10222b" d="M{x+3} {y+7}h4v3h-4zM{x+15} {y+7}h4v3h-4z"/><path fill="#fff0bf" d="M{lamp} {y+4}h2v2h-2z"/></g>')
    seen = None
    for w, d, date, c in cells:
        if d == 0 and date[5:7] != seen:
            if w < weeks - 1 and not (seen is None and int(date[-2:]) > 20):
                b.append(text(f"{dt.date.fromisoformat(date):%b}", X0 + w * SX + 7 * DX, 317, 14.5, t["sign"]))
            seen = date[5:7]
    return doc(W, H, f"{total} contributions in the past year, drawn as a pixel city with one building per active day. Busiest day {best[0]} with {best[1]}.",
               "".join(b) + "</g>", css)

def stats(t, days):
    W, H = 840, 132
    counts = [c for _, c in days]
    run = longest = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    last30, active = sum(counts[-30:]), sum(1 for c in counts if c)
    b = [f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="16" fill="{t["panel"]}" stroke="{t["edge"]}" stroke-width="1.5"/>']
    for i, (n, one, two) in enumerate([(last30, "contributions in", "the last 30 days"), (active, "active days", "this past year"), (longest, "days in a row,", "longest streak")]):
        x = 36 + i * 272
        b.append(text(f"{n:,}", x, 95, 100, t["ramp"][3] if i == 1 else t["accent"], "pixel"))
        x += width(f"{n:,}", 100, "pixel") + 14
        b.append(text(one, x, 62, 21, t["text"]) + text(two, x, 90, 21, t["muted"]))
    return doc(W, H, f"{last30} contributions in the last 30 days, {active} active days, longest streak {longest} days", "".join(b))

def picture(name, x, y, size):
    return f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/png;base64,{LOGOS[name]}"/>'

def journey(t, today):
    """Status comes from the dates, so a role moves from Up next to Now to Completed by itself."""
    month, groups = today.strftime("%Y-%m"), ([], [], [])
    for e in JOURNEY:
        groups[2 if e[3] > month else 0 if e[4] and e[4] < month else 1].append(e)
    b, css, y, said = [], ("@keyframes pulse{50%{transform:scale(1.3)}}.now{animation:pulse 2.4s ease-in-out infinite;"
                           "transform-box:fill-box;transform-origin:center}"), 66, []
    for state, (name, items) in enumerate(zip(("Completed", "Now", "Up next"), groups)):
        if not items:
            continue
        colour = (t["accent"], t["ramp"][3], t["muted"])[state]
        b.append(text(name, 24, y + 21, 25, colour, "pixel"))
        x = 24 + width(name, 25, "pixel") + 12
        b.append(f'<path d="M{x:.0f} {y+14}H386" stroke="{t["track"]}" stroke-width="4" stroke-dasharray="4 4"/>')
        y += 38
        for title, org, dates, *_, mark in items:
            edge = (f'stroke="{t["edge"]}"', f'stroke="{t["ramp"][3]}"', f'stroke="{t["muted"]}" stroke-dasharray="4 4"')[state]
            b.append(f'<path d="M28 {y}h44v4h4v44h-4v4H28v-4h-4V{y+4}h4z" fill="#fff" stroke-width="{3 if state == 1 else 2}" {edge}/>'
                     + picture(mark, 31, y + 7, 38))
            if state == 0:
                tick = "".join(f"M{68+c*3} {y+42+k*3}h3v6h-3z" for c, k in enumerate((1, 2, 1, 0, -1)))
                b.append(f'<path d="M64 {y+36}h21v18h-21z" fill="{t["panel"]}"/><path d="{tick}" fill="{t["ramp"][3]}"/>')
            if state == 1:
                b.append(star(75, y + 3, 9, t["star"], 'class="now"'))
            top = y + (15 if dates else 23)
            b.append(text(title, 92, top, 17.5, t["text"]) + text(org, 92, top + 19, 14.5, t["muted"]))
            if dates:
                b.append(text(dates, 92, top + 37, 14.5, colour if state < 2 else t["muted"]))
            said.append(f"{name}: {title}, {org}" + (f", {dates}" if dates else ""))
            y += 81
        y += 4
    H = JOURNEY_H
    return doc(410, H, "My journey. " + ". ".join(said), panel(410, H, t, "My Journey") + "".join(b), css)

ICONS = {"trophy": """
..GGGGGGGG..
GGGYGGGGGGGG
G.GYGGGGGG.G
G.GYGGGGGG.G
GGGYGGGGGGGG
..GGGGGGGG..
...GGGGGG...
.....GG.....
.....GG.....
...DDDDDD...
...DDDDDD...
""", "medal": """
TTT......TTT
.TTT....TTT.
..TTT..TTT..
...TTTTTT...
....GGGG....
..GGGYYGGG..
..GGYGGGGG..
..GGYGGGGG..
..GGGGGGGG..
...GGGGGG...
.....GG.....
""", "badge": """
.TTTTTTTTTT.
TTTTTTTTTTTT
TTTTTGGTTTTT
TTTTGGGGTTTT
TTGGGGGGGGTT
TTTGGGGGGTTT
TTTGGGGGGTTT
TTTGGTTGGTTT
.TTTTTTTTTT.
...TTTTTT...
.....TT.....
""", "mic": """
....GGGG....
...GGYGGG...
...GGYGGG...
...GGGGGG...
.T.GGGGGG.T.
.T.GGGGGG.T.
.TT.GGGG.TT.
..TTTTTTTT..
.....TT.....
.....TT.....
...TTTTTT...
"""}

def achievements(t):
    W, H = 410, ACH_H
    b = [panel(W, H, t, "Achievements"), text("6+ hackathons", 386, 43, 15, t["muted"], anchor="end")]
    css = "@keyframes shine{0%,88%,100%{opacity:0}92%,96%{opacity:1}}.sh{animation:shine 6s infinite}"
    for i, (icon, what, where, logo) in enumerate(ACHIEVEMENTS):
        y = 74 + i * 70
        b.append(f'<path d="M28 {y}h44v4h4v44h-4v4H28v-4h-4V{y+4}h4z" fill="{t["track"]}"/>'
                 f'<g transform="translate(32 {y+9.5})">{sprite(ICONS[icon].split(), 3)}</g>')
        b.append(star(73, y + 6, 7, t["star"], f'class="sh" opacity="0" style="animation-delay:{i*.5}s"'))
        if logo in LOGOS:
            b.append(f'<rect x="358" y="{y+11}" width="30" height="30" rx="5" fill="#fff"/>' + picture(logo, 361, y + 14, 24))
        elif logo:
            b.append(f'<path transform="translate(360 {y+13}) scale(1.083)" fill="{t["muted"]}" d="{G["icons"][logo]}"/>')
        b.append(text(what, 92, y + 23, 17.5, t["text"]) + text(where, 92, y + 43, 14.5, t["muted"]))
    return doc(W, H, "Achievements: " + "; ".join(f"{a}, {c}" for _, a, c, _ in ACHIEVEMENTS) + "; 6+ hackathons", "".join(b), css)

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
  repository{nameWithOwner url isPrivate} contributions(first:1,orderBy:{field:OCCURRED_AT,direction:DESC}){totalCount nodes{occurredAt}}}}}}"""

def fetch():
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": USER, "recent": since}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors") or not res.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {res.get('errors')}")
    u = res["data"]["user"]
    recent = [dict(repo=c["repository"]["nameWithOwner"], url=c["repository"]["url"], commits=c["contributions"]["totalCount"],
                   last=c["contributions"]["nodes"][0]["occurredAt"][:10])
              for c in u["recent"]["commitContributionsByRepository"]
              if not c["repository"]["isPrivate"] and c["contributions"]["nodes"] and c["repository"]["nameWithOwner"].split("/")[1] not in HIDDEN]
    days = [[d["date"], d["contributionCount"]] for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return dict(days=days, recent=recent)

def main():
    data = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else fetch()
    for old in [*OUT.glob("timeline-*.svg"), *OUT.glob("languages-*.svg")]:  # retired pictures
        old.unlink()
    for name, t in THEMES.items():
        for pic, svg in dict(header=header(t), skyline=skyline(t, data["days"]), stats=stats(t, data["days"]),
                             journey=journey(t, dt.date.today()), achievements=achievements(t), toolbox=toolbox(t)).items():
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
