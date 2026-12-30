"""Gera o galho de cerejeira a partir das contribuições do GitHub.

Cada dia com contribuição vira um cacho de flores: quanto mais contribuições, mais cheio e vermelho.
Uso: GITHUB_TOKEN=... python scripts/sakura.py <usuario> <pasta_de_saida>
"""
import json
import math
import os
import random
import sys
import urllib.request

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "rodape": dict(ink="#17110f", bark="#6b5a54", bud="#d9667a",
                      petal=[("#fff3f4", "#f5b3bf"), ("#ffe3e7", "#ee8d9e"), ("#ffc9d1", "#e0566c"), ("#f8909f", "#c8102e")]),
    "rodape-dark": dict(ink="#cfc6c1", bark="#7d716b", bud="#e4576a",
                           petal=[("#fff6f7", "#f7bcc7"), ("#ffe6ea", "#f096a6"), ("#ffccd4", "#e4576a"), ("#fb93a2", "#d0142f")]),
}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{date weekday contributionLevel}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "sakura"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"GitHub recusou a consulta: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], d["weekday"], LEVELS.index(d["contributionLevel"])) for d in w["contributionDays"]] for w in weeks]


WIDTH, HEIGHT, LEFT = 880, 310, 34


class Tree:
    """Galho desenhado sempre igual (semente fixa); só as flores mudam com os dados."""

    def __init__(self):
        self.rnd = random.Random(23)
        self.shapes, self.nodes, self.tips, self.grain = [], [], [], []
        pts = [(-12, 268), (40, 250), (88, 226), (128, 222), (176, 196), (232, 188), (276, 164), (338, 168), (392, 148),
               (450, 154), (508, 132), (566, 139), (622, 120), (684, 126), (738, 106), (796, 108), (846, 90)]
        pts = self.soften(pts)
        self.stroke(pts, 15, 1.6)
        for off in (-0.45, 0.1, 0.5):
            for a in range(0, len(pts) - 14, 11):
                seg = pts[a + self.rnd.randint(0, 4): a + 9]
                w = 15 * (1 - a / len(pts)) * off
                self.grain.append("M" + "L".join(f"{x:.1f} {y + w:.1f}" for x, y in seg))
        side = -1
        for k in range(5, len(pts) - 5, 6):
            f = k / len(pts)
            (x0, y0), (x1, y1) = pts[k - 1], pts[k]
            base = math.atan2(y1 - y0, x1 - x0)
            up = side < 0
            self.grow(x1, y1, base + side * self.rnd.uniform(0.75, 1.1), self.rnd.uniform(84, 118) if up else self.rnd.uniform(52, 76),
                      7.5 * (1 - f) + 2.6, 0, up)
            side = -side
        for x, y in pts[10::5]:
            self.nodes.append((x, y))

    def soften(self, pts):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(4):
                f = k / 4
                g = f * f * (3 - 2 * f) * 0.6 + f * 0.4
                out.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * g + self.rnd.uniform(-1.1, 1.1)))
        return out + [pts[-1]]

    def stroke(self, pts, w0, w1):
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            m = math.hypot(bx - ax, by - ay) or 1
            w = (w0 + (w1 - w0) * (i / (len(pts) - 1)) ** 0.8) * self.rnd.uniform(0.86, 1.14) / 2
            nx, ny = -(by - ay) / m * w, (bx - ax) / m * w
            left.append(f"{x + nx:.1f} {y + ny:.1f}")
            right.append(f"{x - nx:.1f} {y - ny:.1f}")
        self.shapes.append("M" + "L".join(left + right[::-1]) + "Z")

    def grow(self, x, y, ang, length, w, depth, up):
        pts, step, side = [(x, y)], 9, self.rnd.choice((-1, 1))
        n = max(3, int(length / step))
        for i in range(1, n + 1):
            ang += self.rnd.uniform(-0.3, 0.3)
            goal = -0.95 if up else 0.42
            ang += (goal - ang) * 0.09
            x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
            pts.append((x, y))
            if i > 1 and i % 2 == 0:
                self.nodes.append((x, y))
            if depth < 2 and i > 1 and i % 3 == 0 and i < n:
                self.grow(x, y, ang + side * self.rnd.uniform(0.6, 0.95), length * self.rnd.uniform(0.36, 0.52), w * 0.55, depth + 1, up)
                side = -side
        self.nodes.append((x, y))
        self.tips.append((x, y))
        self.stroke(pts, w, max(0.9, w * 0.28))


def place(weeks, nodes):
    """Prende cada dia com contribuição ao ponto livre do galho mais perto da sua semana."""
    free, out = list(nodes), []
    days = [(i, wd, lv) for i, w in enumerate(weeks) for _, wd, lv in w if lv]
    for i, wd, lv in sorted(days, key=lambda d: -d[2]):
        if not free:
            free = list(nodes)
        x = LEFT + i * (WIDTH - 2 * LEFT) / (len(weeks) - 1)
        best = min(free, key=lambda p: abs(p[0] - x) + abs(p[1] - (70 + wd * 24)) * 0.12)
        free.remove(best)
        out.append((best[0], best[1], lv, i))
    return sorted(out, key=lambda c: c[3])


def render(weeks, t):
    tree, rnd = Tree(), random.Random(5)
    clusters, spots = [], []
    for x, y, level, i in place(weeks, tree.nodes):
        items = []
        n = 2 + level
        turn = rnd.uniform(0, 6.28)
        for k in range(n):
            a, r = turn + k * 6.283 / n, (7.5 + level * 1.1) * rnd.uniform(0.75, 1.1)
            s = (0.72 + level * 0.075) * rnd.uniform(0.85, 1.12)
            tilt = rnd.uniform(0.68, 1)
            items.append(
                f'<use href="#f{level}" transform="translate({math.cos(a) * r:.1f} {math.sin(a) * r:.1f}) '
                f'rotate({rnd.randint(0, 359)}) scale({s:.2f} {s * tilt:.2f})"/>'
            )
        items.append(f'<use href="#f{level}" transform="rotate({rnd.randint(0, 71)}) scale({0.85 + level * 0.09:.2f})"/>')
        clusters.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="f" style="animation-delay:{i * 0.08 - 8:.2f}s">{"".join(items)}</g></g>')
        spots.append((x, y, level))

    taken = [(x, y) for x, y, _ in spots]
    buds = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.7, 2.7):.1f}"/>'
        for x, y in tree.tips if all(math.hypot(x - a, y - b) > 14 for a, b in taken)
    )
    fall = []
    for _ in range(min(30, len(spots) * 3)):
        x, y, level = rnd.choice(spots)
        dur = rnd.uniform(8, 15)
        fall.append(
            f'<g transform="translate({x:.0f} {y:.0f})"><path class="p" fill="{t["petal"][min(level, 3) - 1][1]}" d="M0 0C-5-3-5-9-1.200-11L0-9.500L1.200-11C5-9 5-3 0 0Z" '
            f'style="--x:{rnd.randint(40, 190)}px;--y:{HEIGHT + 14 - y:.0f}px;--r:{rnd.randint(250, 900)}deg;'
            f'animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/></g>'
        )

    petal = "M0 0C-4.500-1.800-6.600-6.600-4-9.800C-3-11-1.600-11.300-.8-11L0-9.600L.8-11C1.600-11.300 3-11 4-9.800C6.600-6.600 4.500-1.800 0 0Z"
    defs = ""
    for k, (edge, core) in enumerate(t["petal"], 1):
        red = "#8f0a20" if k < 4 else "#5c0410"
        defs += (
            f'<radialGradient id="g{k}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="11.500"><stop offset=".12" stop-color="{core}"/><stop offset=".8" stop-color="{edge}"/></radialGradient>'
            f'<g id="f{k}"><g fill="url(#g{k})" stroke="{core}" stroke-width=".5">'
            + "".join(f'<path d="{petal}" transform="rotate({a})"/>' for a in range(0, 360, 72))
            + f'</g><path d="{"".join(f"M0 0L{math.sin(a) * 4.6:.1f} {-math.cos(a) * 4.6:.1f}" for a in [q * 0.785 + 0.3 for q in range(8)])}" stroke="{red}" stroke-width=".5"/>'
            + "".join(f'<circle cx="{math.sin(a) * 4.8:.1f}" cy="{-math.cos(a) * 4.8:.1f}" r=".75" fill="{red}"/>' for a in [q * 0.785 + 0.3 for q in range(8)])
            + "</g>"
        )
    title = "Galho de cerejeira em flor, com pétalas caindo"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{title}"><title>{title}</title>
<style>.f{{animation:f 26s ease-in-out infinite backwards}}@keyframes f{{0%{{transform:scale(0) rotate(-50deg)}}5%{{transform:scale(1.1)}}7%,30%{{transform:none}}42%{{transform:rotate(5deg)}}54%{{transform:rotate(-4deg)}}66%{{transform:rotate(4deg)}}78%,95%{{transform:none}}100%{{transform:scale(0) rotate(40deg)}}}}
.p{{animation:p 9s linear infinite}}@keyframes p{{0%{{transform:none;opacity:0}}8%{{opacity:1}}85%{{opacity:1}}100%{{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}}}
@media(prefers-reduced-motion:reduce){{.f{{animation:none}}.p{{display:none}}}}</style>
<defs>{defs}</defs>
<path d="{''.join(tree.shapes)}" fill="{t['ink']}" stroke="{t['ink']}" stroke-width=".6" stroke-linejoin="round"/>
<path d="{''.join(tree.grain)}" fill="none" stroke="{t['bark']}" stroke-width=".9" stroke-linecap="round" opacity=".7"/>
<g fill="{t['bud']}">{buds}</g>
{''.join(clusters)}{''.join(fall)}
</svg>"""


def main():
    login, out = sys.argv[1], sys.argv[2]
    weeks = fetch(login, os.environ["GITHUB_TOKEN"])
    os.makedirs(out, exist_ok=True)
    for name, theme in THEMES.items():
        with open(os.path.join(out, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render(weeks, theme))


if __name__ == "__main__":
    main()
