"""Erzeugt die gezeichneten Deko-Ebenen (Baumreihen, Gräser) als SVG."""
import random, math
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "public" / "img" / "deko"
OUT.mkdir(parents=True, exist_ok=True)

def pine(x, base, h, w, col, rnd):
    tiers = rnd.randint(4, 6)
    pts = []
    top = base - h
    # left side zigzag down, right side zigzag up
    left, right = [], []
    for i in range(tiers):
        t = (i + 1) / tiers
        y = top + h * 0.92 * t
        ww = w * (0.18 + 0.82 * t) / 2
        left.append((x - ww * rnd.uniform(.9, 1.1), y))
        left.append((x - ww * 0.45, y - h * 0.05))
        right.append((x + ww * 0.45, y - h * 0.05))
        right.append((x + ww * rnd.uniform(.9, 1.1), y))
    path = [(x, top)] + left + [(x - w * .06, base)] + [(x + w * .06, base)] + list(reversed(right))
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in path) + "Z"
    return f'<path d="{d}" fill="{col}"/>'

def decid(x, base, h, w, col, rnd):
    r = w / 2
    cy = base - h + r
    blobs = []
    for _ in range(7):
        bx = x + rnd.uniform(-r * .6, r * .6); by = cy + rnd.uniform(-r * .3, r * .6)
        br = r * rnd.uniform(.45, .75)
        blobs.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="{col}"/>')
    trunk = f'<rect x="{x-w*.05:.1f}" y="{cy:.1f}" width="{w*.1:.1f}" height="{base-cy:.1f}" fill="{col}"/>'
    return trunk + "".join(blobs)

def treeline(name, W, H, col, count, hmin, hmax, seed, ground_col=None):
    rnd = random.Random(seed)
    parts = []
    xs = sorted(rnd.uniform(-40, W + 40) for _ in range(count))
    for x in xs:
        h = rnd.uniform(hmin, hmax)
        if rnd.random() < .72:
            parts.append(pine(x, H - 8, h, h * rnd.uniform(.38, .5), col, rnd))
        else:
            parts.append(decid(x, H - 8, h * .8, h * .6, col, rnd))
    # wellige Bodenlinie
    pts = [(0, H)] + [(i, H - 14 - 8 * math.sin(i / 90 + seed) - rnd.uniform(0, 4)) for i in range(0, W + 41, 40)] + [(W, H)]
    parts.append('<path d="M' + " L".join(f"{a:.0f},{b:.1f}" for a, b in pts) + f'Z" fill="{ground_col or col}"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">{"".join(parts)}</svg>'
    (OUT / name).write_text(svg)

treeline("baeume-fern.svg", 2400, 380, "#9bb39a", 70, 140, 300, 3)
treeline("baeume-mitte.svg", 2400, 380, "#4f7a58", 55, 160, 340, 7)
treeline("baeume-nah.svg", 2400, 420, "#1d3e2a", 34, 220, 400, 11)

# Gräser / Farne / Heide als Vordergrund
def grass(name, W, H, seed, cols=("#2c5a39", "#3f7348", "#56864f", "#1f4a30")):
    rnd = random.Random(seed)
    parts = []
    for _ in range(int(W / 2.2)):
        x = rnd.uniform(0, W); h = rnd.uniform(H * .25, H * .95)
        bend = rnd.uniform(-28, 28); w = rnd.uniform(3, 7)
        c = rnd.choice(cols)
        parts.append(f'<path d="M{x-w:.1f},{H} Q{x+bend*.4:.1f},{H-h*.55:.1f} {x+bend:.1f},{H-h:.1f} Q{x+bend*.35+1:.1f},{H-h*.5:.1f} {x+w:.1f},{H}Z" fill="{c}"/>')
    # Farne
    for _ in range(int(W / 120)):
        x = rnd.uniform(0, W); h = rnd.uniform(H * .5, H * 1.0); ang = rnd.uniform(-.5, .5)
        c = rnd.choice(cols[:2])
        stem = []
        for k in range(14):
            t = k / 14; sx = x + math.sin(ang) * h * t; sy = H - h * t
            lw = (1 - t) * h * .28 + 4
            for s in (-1, 1):
                ex = sx + s * lw * math.cos(ang); ey = sy - lw * .35
                stem.append(f'<path d="M{sx:.1f},{sy:.1f} Q{(sx+ex)/2:.1f},{ey-6:.1f} {ex:.1f},{ey:.1f} Q{(sx+ex)/2:.1f},{ey+4:.1f} {sx:.1f},{sy+5:.1f}Z" fill="{c}"/>')
        parts.append("".join(stem))
    # Heideblüten
    for _ in range(int(W / 7)):
        x = rnd.uniform(0, W); y = H - rnd.uniform(H * .2, H * .75)
        if rnd.random() < .5:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(2,4.2):.1f}" fill="{rnd.choice(["#c76aa0","#b55a92","#d98bb7","#e7c35a"])}"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">{"".join(parts)}</svg>'
    (OUT / name).write_text(svg)

grass("gras-vorne.svg", 2400, 200, 5)
grass("gras-hinten.svg", 2400, 160, 9, cols=("#557f55", "#6b9363", "#7aa06e", "#4b7650"))
print("ok", [p.name for p in OUT.iterdir()])
