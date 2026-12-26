import math, random

T, LIGHT, BOOM = 10.0, 3.2, 5.7
CX, FLOOR, CELL = 450, 320, 26
GLYPHS = {
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "i": "010 000 110 010 010 010 111",
    ":": "00 11 11 00 11 11 00",
    ")": "100 010 001 001 001 010 100",
}


def render():
    css = ["@keyframes fl{50%{transform:rotate(40deg) scale(.65)}}.flick{animation:fl .14s linear infinite}"
           "@keyframes b{50%{opacity:0}}.blink{animation:b 1s step-end infinite}"]
    random.seed(7)

    def anim(name, *frames):
        steps = "".join(f"{t / T * 100:.2f}%{{{s}}}" for t, s in frames)
        css.append(f"@keyframes {name}{{{steps}}}.{name}{{animation:{name} {T}s linear both}}")
        return name

    def move(x, y, extra=""):
        return f"transform:translate({x:.0f}px,{y:.0f}px){extra}"

    def show(name, at):
        return anim(name, (0, "opacity:0"), (at, "opacity:0"), (at + .05, "opacity:1"), (T, "opacity:1"))

    letters, column = [], 0
    for n, (char, gap) in enumerate(zip("Hi:)", (1, 3, 1, 0))):
        rows = GLYPHS[char].split()
        width = len(rows[0])
        x, y = 216 + (column + width / 2) * CELL, 200
        away = move(CX - x, FLOOR - y, f" scale(.1) rotate({(n - 1.5) * 160:.0f}deg);opacity:0")
        home = move(0, 0, " scale(1) rotate(0deg);opacity:1")
        start = BOOM + .15 + n * .12
        anim(f"l{n}", (0, away), (start, away + ";animation-timing-function:ease-out"),
             (start + .6, move(0, -18, " scale(1.15) rotate(0deg);opacity:1")), (start + .9, home), (T, home))
        pixels = "".join(
            f'<rect x="{c * CELL - width * CELL / 2:.0f}" y="{r * CELL - 91}" width="{CELL - 3}" height="{CELL - 3}"/>'
            for r, row in enumerate(rows) for c, bit in enumerate(row) if bit == "1")
        letters.append(f'<g transform="translate({x:.0f},{y})"><g class="l{n}">{pixels}</g></g>')
        column += width + gap
    letters.append(f'<g class="{show("cur", BOOM + 1.8)}"><rect class="blink" x="710" y="268" width="75" height="23"/></g>')

    def pose(y, angle, opacity=1, easing="", dx=0):
        return move(CX + dx, y, f" rotate({angle}deg);opacity:{opacity}" +
                    (f";animation-timing-function:{easing}" if easing else ""))

    start = pose(-80, -30, 0)
    tremble = [(4.8 + k * .1, pose(FLOOR, 6 if k % 2 else -6, dx=4 if k % 2 else -4)) for k in range(9)]
    anim("bomb", (0, start), (.5, pose(-80, -30, 1, "cubic-bezier(.5,0,1,.8)")),
         (1.9, pose(FLOOR, 12, 1, "ease-out")), (2.25, pose(FLOOR - 75, 4, 1, "ease-in")),
         (2.6, pose(FLOOR, -4, 1, "ease-out")), (2.75, pose(FLOOR - 14, -2, 1, "ease-in")),
         (2.9, pose(FLOOR, 0)), (4.7, pose(FLOOR, 0)), *tremble, (BOOM, pose(FLOOR, 0)),
         (BOOM + .03, pose(FLOOR, 0, 0)), (T, pose(FLOOR, 0, 0)))

    p = [(42, -59), (64, -102), (32, -134), (94, -138)]
    pts = [tuple((1 - t) ** 3 * p[0][i] + 3 * (1 - t) ** 2 * t * p[1][i] + 3 * (1 - t) * t * t * p[2][i]
                 + t ** 3 * p[3][i] for i in (0, 1)) for t in (k / 200 for k in range(201))]
    length = [0]
    for a, b in zip(pts, pts[1:]):
        length.append(length[-1] + math.dist(a, b))

    def at(part):
        return pts[next(i for i, d in enumerate(length) if d >= part * length[-1])]

    hidden = move(*at(1), ";opacity:0")
    path = [(LIGHT + (BOOM - LIGHT) * k / 14, move(*at(1 - k / 14), ";opacity:1")) for k in range(15)]
    anim("spark", (0, hidden), (LIGHT - .02, hidden), *path, (BOOM + .03, move(*at(0), ";opacity:0")), (T, hidden))
    anim("ignite", (0, "transform:scale(0)"), (LIGHT, "transform:scale(0)"), (LIGHT + .15, "transform:scale(2.4)"),
         (LIGHT + .4, "transform:scale(1)"), (T, "transform:scale(1)"))
    anim("burn", (0, "stroke-dashoffset:0"), (LIGHT, "stroke-dashoffset:0"),
         (BOOM, "stroke-dashoffset:100"), (T, "stroke-dashoffset:100"))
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
            '<g class="spark"><g class="ignite"><g class="flick"><circle r="15" fill="url(#f)"/>'
            '<path d="M-22 0H22M0-22V22M-13-13L13 13M-13 13L13-13" stroke="#ffd43b" stroke-width="2.5"/>'
            f'<circle r="5" fill="#fff"/></g>{drips}</g></g></g>')

    gone = "transform:scale(0);opacity:0"
    anim("fire", (0, gone), (BOOM - .02, gone), (BOOM + .02, "transform:scale(.2);opacity:1"),
         (BOOM + .4, "transform:scale(1.7);opacity:1"), (BOOM + 1.3, "transform:scale(2.4);opacity:0"), (T, gone))
    anim("wave", (0, gone), (BOOM - .02, gone), (BOOM + .02, "transform:scale(.1);opacity:1"),
         (BOOM + 1.1, "transform:scale(8);opacity:0"), (T, gone))
    boom = ['<circle class="fire" r="110" fill="url(#f)"/>',
            '<circle class="wave" r="90" fill="none" stroke="#fff" stroke-width="5" vector-effect="non-scaling-stroke"/>']
    for i in range(48):
        a, r = random.uniform(0, 2 * math.pi), random.uniform(140, 480)
        end = BOOM + random.uniform(.9, 1.8)
        x, y, size = r * math.cos(a), r * math.sin(a) * .8, random.randint(4, 12)
        hide = move(0, 0, ";opacity:0")
        anim(f"d{i}", (0, hide), (BOOM - .02, hide),
             (BOOM + .02, move(0, 0, ";opacity:1;animation-timing-function:cubic-bezier(.1,.7,.4,1)")),
             (end - .5, move(x * .85, y * .85, ";opacity:1")), (end, move(x, y + 90, ";opacity:0")), (T, hide))
        color = random.choice(["#fff", "#ffe566", "#ff9a00", "#ff4d00", "#8a8f98"])
        boom.append(f'<rect class="d{i}" width="{size}" height="{size}" fill="{color}"/>')
    anim("flash", (0, "opacity:0"), (BOOM - .02, "opacity:0"), (BOOM + .02, "opacity:.95"),
         (BOOM + .65, "opacity:0"), (T, "opacity:0"))
    jolts = [(.05, -16, 10), (.15, 13, -11), (.25, -10, -7), (.35, 8, 7), (.45, -5, 3), (.55, 3, -2)]
    anim("shake", (0, move(0, 0)), (BOOM, move(0, 0)), *[(BOOM + t, move(x, y)) for t, x, y in jolts],
         (BOOM + .7, move(0, 0)), (T, move(0, 0)))
    back = show("back", BOOM)

    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" width="900" height="420">'
            f'<style>{"".join(css)}</style><defs><radialGradient id="f">'
            '<stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#ffe566"/>'
            '<stop offset=".6" stop-color="#ff6a00"/><stop offset="1" stop-color="#c00" stop-opacity="0"/>'
            '</radialGradient><radialGradient id="ball" cx=".35" cy=".3" r=".75">'
            '<stop offset="0" stop-color="#60687a"/><stop offset=".5" stop-color="#1c1f27"/>'
            '<stop offset="1" stop-color="#050608"/></radialGradient></defs>'
            f'<rect width="900" height="420" fill="#000"/><rect class="{back}" width="900" height="420" fill="#0d1117"/>'
            f'<g class="shake" fill="#3fd67a">{"".join(letters)}</g>{bomb}'
            f'<g transform="translate({CX},{FLOOR})">{"".join(boom)}</g>'
            '<rect class="flash" width="900" height="420" fill="#fff"/></svg>')


if __name__ == "__main__":
    with open("banner.svg", "w", encoding="utf-8") as f:
        f.write(render())
