#!/usr/bin/env python3
"""banner.svg: чёрный экран -> круглая бомба с фитилём -> взрыв -> консоль в стиле neofetch."""
import collections, json, math, os, random, urllib.request
from xml.sax.saxutils import escape

USER, T = "MrAmirkas", 20.0  # T: длина цикла анимации, сек

# ===== ТВОИ ДАННЫЕ: замени N/A на своё =====
INFO = {
    "Role": "N/A",
    "Focus": "N/A",
    "Stack.Frontend": "N/A",
    "Stack.Backend": "N/A",
    "Stack.Scripting": "N/A",
    "Stack.Database": "N/A",
    "Environment": "linux, git, github",
    "Interests": "N/A",
    "Contact.GitHub": "github.com/MrAmirkas",
    "Contact.Telegram": "N/A",
}
TAGLINE = "Welcome to my profile"
STATS = ["Repositories", "Stars", "Followers", "Contributions", "Languages"]
COLORS = ["#30363d", "#ff5059", "#3ff07f", "#ffd966", "#4f8fff", "#a95cf5", "#40f0d0", "#e6edf3"]


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if "errors" in res:
        raise SystemExit(res["errors"])
    return res["data"]["user"]


def fetch():
    u = gql("query($u:String!){user(login:$u){followers{totalCount} "
            "repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100){totalCount "
            "nodes{stargazerCount isFork languages(first:10){edges{size node{name}}}}} "
            "contributionsCollection{contributionYears}}}", u=USER)
    total = 0
    for y in u["contributionsCollection"]["contributionYears"]:
        c = gql("query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){"
                "contributionsCollection(from:$a,to:$b){contributionCalendar{totalContributions}}}}",
                u=USER, a=f"{y}-01-01T00:00:00Z", b=f"{y}-12-31T23:59:59Z")
        total += c["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    repos = u["repositories"]
    langs = collections.Counter()
    for r in repos["nodes"]:
        if not r["isFork"]:
            for e in r["languages"]["edges"]:
                langs[e["node"]["name"]] += e["size"]
    return [repos["totalCount"], sum(r["stargazerCount"] for r in repos["nodes"]),
            u["followers"]["totalCount"], total,
            ", ".join(n for n, _ in langs.most_common(3)) or "N/A"]


def silhouette():
    """ASCII-силуэт: голова и плечи, края сглажены символами + * c s #."""
    def inside(x, y):
        head = ((x - 15.5) / 8) ** 2 + ((y - 4.7) / 4.8) ** 2 <= 1
        body = y > 9.7 and ((x - 15.5) / 15.5) ** 2 + ((y - 19.3) / 9.6) ** 2 <= 1
        return head or body

    for r in range(19):
        line = ""
        for c in range(31):
            f = sum(inside(c + (i + .5) / 4, r + (j + .5) / 4) for i in range(4) for j in range(4)) / 16
            line += "+*cs#"[min(int(f * 5), 4)] if f else " "
        yield line


def render(stats):
    css = ["text{white-space:pre}@keyframes b{50%{fill-opacity:0}}.blink{animation:b 1s step-end infinite}"
           "@keyframes fl{50%{transform:rotate(40deg) scale(.65)}}.flick{animation:fl .14s linear infinite}"]
    random.seed(7)
    boom_at = 4.0

    def anim(name, *frames):
        steps = "".join(f"{t / T * 100:.2f}%{{{s}}}" for t, s in frames)
        css.append(f"@keyframes {name}{{{steps}}}.{name}{{animation:{name} {T}s linear infinite both}}")
        return name

    def show(name, t, prop="opacity"):
        return anim(name, (0, f"{prop}:0"), (t, f"{prop}:0"), (t + .05, f"{prop}:1"), (T, f"{prop}:1"))

    def move(x, y, extra=""):
        return f"transform:translate({x:.0f}px,{y:.0f}px){extra}"

    # --- консоль ---
    head = f"{USER.lower()}@github"
    body = [f'<text class="{show(f"a{r}", boom_at + .5 + r * .06)}" x="48" y="{130 + r * 17}" '
            f'font-size="15" font-weight="bold" fill="#3fd67a">{line}</text>'
            for r, line in enumerate(silhouette())]
    body.append(f'<g class="{show("hd", boom_at + .5)}"><text x="396" y="62" font-size="21" font-weight="bold" '
                f'fill="#4ee6a8">{head}</text><path d="M396 74H760" stroke="#4ee6a8" stroke-width="2"/></g>')
    for i, (key, value) in enumerate(list(INFO.items()) + list(zip(STATS, stats))):
        body.append(f'<text class="{show(f"r{i}", boom_at + .7 + i * .12)}" x="396" y="{106 + i * 25}" '
                    f'font-weight="bold" fill="#f0f6fc">{key}: <tspan font-weight="normal" fill="#7ee2a8">'
                    f'{escape(str(value))}</tspan></text>')
    squares = "".join(f'<rect x="{396 + i * 32}" y="482" width="23" height="23" rx="3" fill="{c}"/>'
                      for i, c in enumerate(COLORS))
    typed = "".join(f'<tspan class="{show(f"k{i}", boom_at + 3.1 + i * .07, "fill-opacity")}">{escape(c)}</tspan>'
                    for i, c in enumerate(TAGLINE))
    cursor = show("cur", boom_at + 3.1 + len(TAGLINE) * .07, "fill-opacity")
    body.append(f'<g class="{show("sq", boom_at + 2.6)}">{squares}</g>'
                f'<g class="{show("pr", boom_at + 2.8)}" fill="#3fd67a">'
                f'<text x="48" y="544">┌────(<tspan font-weight="bold">{head}</tspan>)-[~]</text>'
                f'<text x="48" y="564">└──$ <tspan fill="#f0f6fc">{typed}</tspan>'
                f'<tspan class="{cursor}"><tspan class="blink">█</tspan></tspan></text></g>')
    anim("term", (0, "opacity:0"), (boom_at + .05, "opacity:0"), (boom_at + .15, "opacity:1"),
         (T - 1, "opacity:1"), (T - .4, "opacity:0"), (T, "opacity:0"))
    jolts = [(.05, -16, 10), (.15, 13, -11), (.25, -10, -7), (.35, 8, 7), (.45, -5, 3), (.55, 3, -2)]
    anim("shake", (0, move(0, 0)), (boom_at, move(0, 0)),
         *[(boom_at + t, move(x, y)) for t, x, y in jolts], (boom_at + .7, move(0, 0)), (T, move(0, 0)))

    # --- круглая бомба: падает, отскакивает, дрожит, пока горит фитиль ---
    def pose(x, y, angle, opacity=1, easing=""):
        return move(x, y, f" rotate({angle}deg);opacity:{opacity}" +
                    (f";animation-timing-function:{easing}" if easing else ""))

    start = pose(450, -50, -25, 0)
    tremble = [(3.3 + k * .1, pose(450 + (4 if k % 2 else -4), 360, 6 if k % 2 else -6)) for k in range(7)]
    anim("bomb", (0, start), (.6, pose(450, -50, -25, 1, "cubic-bezier(.4,.1,.8,.7)")),
         (2.5, pose(450, 360, 10, 1, "ease-out")), (2.85, pose(450, 285, 3, 1, "ease-in")),
         (3.2, pose(450, 360, -3)), *tremble, (boom_at, pose(450, 360, 0)),
         (boom_at + .03, pose(450, 360, 0, 0)), (T, start))

    p = [(42, -59), (64, -102), (32, -134), (94, -138)]  # кривая фитиля
    pts = [tuple((1 - t) ** 3 * p[0][i] + 3 * (1 - t) ** 2 * t * p[1][i] + 3 * (1 - t) * t * t * p[2][i]
                 + t ** 3 * p[3][i] for i in (0, 1)) for t in (k / 200 for k in range(201))]
    length = [0]
    for a, b in zip(pts, pts[1:]):
        length.append(length[-1] + math.dist(a, b))

    def at(part):  # точка на фитиле по доле его длины
        return pts[next(i for i, d in enumerate(length) if d >= part * length[-1])]

    path = [(.6 + (boom_at - .6) * k / 14, move(*at(1 - k / 14), ";opacity:1")) for k in range(15)]
    hidden = move(*at(1), ";opacity:0")
    anim("spark", (0, hidden), (.55, hidden), *path, (boom_at + .03, move(*at(0), ";opacity:0")), (T, hidden))
    anim("burn", (0, "stroke-dashoffset:0"), (.6, "stroke-dashoffset:0"),
         (boom_at, "stroke-dashoffset:100"), (T, "stroke-dashoffset:100"))
    drips = ""
    for i in range(7):
        dx, dy = random.randint(-38, 38), random.randint(-10, 48)
        css.append(f"@keyframes s{i}{{to{{transform:translate({dx}px,{dy}px);opacity:0}}}}"
                   f".s{i}{{animation:s{i} {.3 + i * .05:.2f}s linear infinite}}")
        drips += f'<circle class="s{i}" r="2.5" fill="#ffb020"/>'
    bomb = ('<g class="bomb"><path class="burn" d="M42-59C64-102 32-134 94-138" pathLength="100" '
            'stroke-dasharray="100 200" fill="none" stroke="#d9a066" stroke-width="6" stroke-linecap="round"/>'
            '<rect x="-19" y="-11" width="38" height="20" rx="3" fill="#4b5563" stroke="#aab2bd" '
            'stroke-width="2" transform="translate(36,-50) rotate(35)"/>'
            '<circle r="60" fill="url(#ball)" stroke="#8b949e" stroke-width="2.5"/>'
            '<ellipse cx="-24" cy="-27" rx="17" ry="9" transform="rotate(-42 -24 -27)" fill="#fff" opacity=".45"/>'
            '<g class="spark"><g class="flick"><circle r="15" fill="url(#f)"/>'
            '<path d="M-22 0H22M0-22V22M-13-13L13 13M-13 13L13-13" stroke="#ffd43b" stroke-width="2.5"/>'
            f'<circle r="5" fill="#fff"/></g>{drips}</g></g>')

    # --- взрыв: огненный шар, ударная волна, осколки, вспышка ---
    gone = "transform:scale(0);opacity:0"
    anim("fire", (0, gone), (boom_at - .02, gone), (boom_at + .02, "transform:scale(.2);opacity:1"),
         (boom_at + .4, "transform:scale(1.7);opacity:1"), (boom_at + 1.3, "transform:scale(2.4);opacity:0"), (T, gone))
    anim("wave", (0, gone), (boom_at - .02, gone), (boom_at + .02, "transform:scale(.1);opacity:1"),
         (boom_at + 1.1, "transform:scale(8);opacity:0"), (T, gone))
    boom = ['<circle class="fire" r="110" fill="url(#f)"/>',
            '<circle class="wave" r="90" fill="none" stroke="#fff" stroke-width="5" vector-effect="non-scaling-stroke"/>']
    for i in range(48):
        a, r = random.uniform(0, 2 * math.pi), random.uniform(140, 480)
        end = boom_at + random.uniform(.9, 1.8)
        x, y, size = r * math.cos(a), r * math.sin(a) * .8, random.randint(4, 12)
        hide = move(0, 0, ";opacity:0")
        anim(f"d{i}", (0, hide), (boom_at - .02, hide),
             (boom_at + .02, move(0, 0, ";opacity:1;animation-timing-function:cubic-bezier(.1,.7,.4,1)")),
             (end - .5, move(x * .85, y * .85, ";opacity:1")), (end, move(x, y + 90, ";opacity:0")), (T, hide))
        color = random.choice(["#fff", "#ffe566", "#ff9a00", "#ff4d00", "#8a8f98"])
        boom.append(f'<rect class="d{i}" width="{size}" height="{size}" fill="{color}"/>')
    anim("flash", (0, "opacity:0"), (boom_at - .02, "opacity:0"), (boom_at + .02, "opacity:.95"),
         (boom_at + .65, "opacity:0"), (T, "opacity:0"))

    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" width="900" height="600" '
            'xml:space="preserve" font-family="\'Courier New\',Courier,\'DejaVu Sans Mono\',monospace" '
            f'font-size="16"><style>{"".join(css)}</style><defs><radialGradient id="f">'
            '<stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#ffe566"/>'
            '<stop offset=".6" stop-color="#ff6a00"/><stop offset="1" stop-color="#c00" stop-opacity="0"/>'
            '</radialGradient><radialGradient id="ball" cx=".35" cy=".3" r=".75">'
            '<stop offset="0" stop-color="#60687a"/><stop offset=".5" stop-color="#1c1f27"/>'
            '<stop offset="1" stop-color="#050608"/></radialGradient></defs>'
            '<rect width="900" height="600" fill="#000"/><g class="term"><g class="shake">'
            f'<rect x="-20" y="-20" width="940" height="640" fill="#0d1117"/>{"".join(body)}</g></g>'
            f'{bomb}<g transform="translate(450,360)">{"".join(boom)}</g>'
            '<rect class="flash" width="900" height="600" fill="#fff"/></svg>')


if __name__ == "__main__":
    # без токена (локально) вместо статистики будет N/A
    stats = fetch() if os.environ.get("GH_TOKEN") else ["N/A"] * len(STATS)
    with open("banner.svg", "w", encoding="utf-8") as f:
        f.write(render(stats))
