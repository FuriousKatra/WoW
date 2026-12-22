import math
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from model import coverage, np, paper, profile, sweep, water

W, H, FPS, SECONDS = 1920, 1080, 24, 32
BG, PANEL, GRID = "#06121e", "#0c2031", "#18354a"
FG, DIM, AQUA, GOLD, RED = "#f2f8ff", "#9bb9ce", "#56e6d2", "#ffd28b", "#ff806c"
BLUE = "#4abaff"
x, y, length = profile(.4)
env, touch = paper(y, .2)
rows = np.array(list(sweep()))
delta = rows[:, 4] - rows[:, 3]


@lru_cache(None)
def font(size, bold):
    face = "Bold" if bold else "Medium"
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{face}.otf", size)


def text(x, y, s, size=30, color=FG, anchor="lm", bold=False):
    f = font(size, bold)
    left, _, right, _ = d.textbbox((x, y), s, font=f, anchor=anchor)
    assert left >= 0 and right <= W, s
    d.text((x, y), s, font=f, fill=color, anchor=anchor)


def ease(t):
    u = min(1, max(0, t))
    return u * u * (3 - 2 * u)


def panel(l, title, detail):
    d.rounded_rectangle((l, 146, l + 890, 914), 18, PANEL, GRID, 2)
    text(l + 36, 201, title, 38, FG, bold=True)
    text(l + 852, 201, detail, 27, DIM, "rm")
    for j in range(9):
        d.line((l + 25, 258 + j * 56, l + 865, 258 + j * 56), GRID, 1)
    for j in range(16):
        d.line((l + 25 + j * 56, 258, l + 25 + j * 56, 706), GRID, 1)


def mesh(t):
    panel(54, "Folded surface", "Illustrative geometry")
    phase = 38 * math.sin(t * .55)
    for j in range(60, -1, -1):
        v = j / 60
        line = [(int(128 + i * 4 + v * 175 + phase * (v - .5)),
                 int(565 - v * 250 + i * .27 + 110 * math.sin(i * math.pi / 48) ** 2))
                for i in range(145)]
        d.polygon(line + [(a, b + (60 if not j else 7)) for a, b in reversed(line)], "#183f5d")
        d.line(line, AQUA if j == 30 else "#4883a6" if j % 4 == 0 else "#265371", 5 if j == 30 else 2)
        if j % 3 == 0:
            for i in range(0, 145, 4):
                a, b = line[i]
                d.line((a, b, a + 8, b - 12), "#5487a2", 1)
    text(95, 804, "One slice through the folds", 39, AQUA, bold=True)
    text(95, 862, "A repeating groove, not an anatomical scan.", 31, DIM)


def diagram(l, mode, angle, progress, t):
    wipe = mode == "paper"
    neutral = mode == "slice"
    color = GOLD if wipe else AQUA
    title = "Dry paper" if wipe else "Bidet spray" if not neutral else "Cross-section"
    detail = "Tip radius  /  0.20 pitch" if wipe else f"{angle:.0f}° from vertical" if not neutral else "Depth  /  0.40 pitch"
    panel(l, title, detail)
    origin, wet = water(x, y, angle)
    mask = touch if wipe else wet
    scale = 760
    sx = l + 65
    sy = 359
    curve = [(sx + i, sy + int(y[round(i / scale * 1000) % 1000] * scale))
             for i in range(scale + 1)]
    d.polygon(curve + [(sx + scale, 724), (sx, 724)], "#1a405d")
    for k in range(1, 10):
        pts = [(a, b + k * 6) for a, b in curve]
        d.line(pts, "#325e7a", 1)
    d.line(curve, "#92bad5", 5)
    if wipe and progress > 0:
        end = int(progress * scale)
        path = [(sx + i, sy - 5 + int(env[round(i / scale * 1000) % 1000] * scale))
                for i in range(end + 1)]
        if end:
            for h in [38, 25, 12]:
                d.line([(a, b - h) for a, b in path], "#fff4d8", 12)
            for a, b in path[::23]:
                d.line((a, b - 44, a, b - 8), "#c9ad7d", 2)
    elif not neutral:
        active = np.flatnonzero(wet & (origin <= progress))
        for k in active[::16]:
            a, b = sx + scale * x[k], sy + scale * y[k]
            slope = math.tan(math.radians(angle))
            span = min(b - 259, (a - sx + 29) / max(.001, slope))
            d.line((a - slope * span, b - span, a, b), "#1c5778", 3)
            for j in range(4):
                h = (j * 104 + k * 19 - t * 315) % 416
                if h + 16 < span:
                    d.line((a - slope * h, b - h, a - slope * (h + 16), b - h - 16), BLUE, 5)
    reached = mask & ((x if wipe else origin) <= progress)
    for i in range(0, 1000, 2):
        a, b = curve[round(i * scale / 1000)]
        c = RED if neutral or not reached[i] else color
        if neutral or not reached[i]:
            if i % 20 == 0:
                d.ellipse((a - 6, b - 6, a + 6, b + 6), c)
        else:
            d.ellipse((a - 4, b - 4, a + 4, b + 4), c)
    if neutral:
        d.line((sx, 308, sx + scale, 308), DIM, 2)
        for xx in (sx, sx + scale):
            d.line((xx, 295, xx, 321), DIM, 3)
        text(l + 445, 277, "Pitch = ridge spacing", 26, DIM, "mm")
        text(l + 40, 804, "Can both methods reach the valley?", 38, FG, bold=True)
        text(l + 40, 862, "Red dots mark the surface to be reached.", 31, RED)
    else:
        score = coverage(reached, length)
        text(l + 40, 802, f"{score:.0f}%", 72, color, bold=True)
        text(l + 850, 806, "Surface length reached", 32, DIM, "rm")
        d.rounded_rectangle((sx - 25, 862, sx + 785, 875), 6, GRID)
        if score > 0:
            d.rounded_rectangle((sx - 25, 862, sx - 25 + 8.1 * score, 875), 6, color)


def grid(t):
    colors = [AQUA, GOLD, "#536e82"]
    seen = min(len(rows), int(ease(t / 2.4) * len(rows)))
    for i in range(6):
        a = 55 + (i % 3) * 613
        b = 171 + (i // 3) * 298
        text(a, b, f"Depth / pitch   0.{i + 1}", 31, bold=True)
        for k in range(112):
            j = i * 112 + k
            v = delta[j]
            c = colors[0 if v > 0 else 1 if v < 0 else 2] if j < seen else GRID
            u, z = a + k % 16 * 35, b + 37 + k // 16 * 29
            d.rounded_rectangle((u, z, u + 30, z + 24), 4, c)
    text(960, 751, "Across: spray angle 0° to 75°     /     Down: paper radius 0.05 to 0.35 × pitch", 31, DIM, "mm")
    for i, (name, test) in enumerate([("Water farther", delta > 0), ("Paper farther", delta < 0), ("Equal reach", delta == 0)]):
        a = 64 + i * 613
        d.rounded_rectangle((a, 819, a + 32, 851), 5, colors[i])
        text(a + 58, 836, name, 36, FG)
        text(a + 543, 835, str(test[:seen].sum()), 64, colors[i] if i < 2 else DIM, "rm", True)


def frame(t):
    global d
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if t < 5:
        heading = "What happens inside a fold?"
        mesh(t)
        diagram(975, "slice", 0, 0, t)
        caption = "We modeled the folds around the anus as repeating grooves."
    elif t < 18:
        tilt = ease((t - 11) / 2.5)
        heading = "Same fold. Two ways to reach it." if t < 11 else "Change only the spray angle."
        p = ease((t - 5) / 3.7)
        diagram(54, "paper", 0, p, t)
        diagram(975, "water", 55 * tilt, p, t)
        caption = ("Red dots mark surface the paper or spray hasn’t reached."
                   if t < 8.7 else "Paper bridges the valley. A vertical spray has a clear path."
                   if t < 11 else "Tilt the spray and the near ridge blocks part of the stream."
                   if t < 14 else "At 55°, paper reaches more of this fold than the spray.")
    elif t < 25:
        heading = "672 comparisons across six fold depths"
        grid(t - 18)
        caption = "These counts depend on the settings we chose. They are not real-world odds."
    else:
        heading = "Which would you use?"
        mesh(t)
        text(1022, 237, "Everyday choice", 36, DIM)
        text(1022, 341, "Rinse gently.", 83, AQUA, bold=True)
        text(1022, 447, "Pat dry.", 83, GOLD, bold=True)
        text(1022, 563, "Then wash your hands with soap.", 43, bold=True)
        d.line((1022, 636, 1840, 636), GRID, 3)
        text(1022, 703, "The model measures direct reach only.", 39)
        text(1022, 767, "It skips runoff, skin motion, friction", 38, DIM)
        text(1022, 820, "and how strongly residue sticks.", 38, DIM)
        caption = "A practical recommendation, not proof of fewer infections."
    text(54, 69, "Water or wipe?", 52, bold=True)
    text(505, 70, heading, 39, FG)
    text(1864, 71, "WoW   /   2D MODEL", 27, AQUA, "rm", True)
    d.line((54, 118, 1865, 118), GRID, 2)
    text(960, 988, caption, 41, FG, "mm", True)
    d.rectangle((0, 1073, W * t / SECONDS, H), AQUA)
    return im


def soundtrack(path):
    rate = 44100
    track = np.zeros(SECONDS * rate)
    rng = np.random.default_rng(12)
    for i in range(128):
        start = i * rate // 4
        u = np.arange(min(rate * 2, len(track) - start)) / rate
        root = [146.83, 110, 130.81, 98][i // 16 % 4]
        f = root * [1, 3, 4, 6, 2, 4, 3, 4][i % 8]
        tone = np.sin(2 * np.pi * f * u) + .17 * np.sin(4 * np.pi * f * u)
        sound = tone * np.exp(-u * 5) * (.11 if i % 2 == 0 else .035)
        if i % 4 == 0:
            sound += .16 * np.sin(2 * np.pi * root / 2 * u) * np.exp(-u * 2)
        if 20 <= i < 72:
            sound += .014 * rng.standard_normal(len(u)) * np.exp(-u * 3)
        track[start:start + len(u)] += sound * np.minimum(1, u * 150)
    track[-rate:] *= np.linspace(1, 0, rate)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "NONE"))
        out.writeframes((track * 30000).astype("<i2").tobytes())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / "sound.wav"
        soundtrack(audio)
        with subprocess.Popen([
            "ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-movflags", "+faststart", "water-or-wipe.mp4"
        ], stdin=subprocess.PIPE) as process:
            for i in range(SECONDS * FPS):
                process.stdin.write(frame(i / FPS).tobytes())
            process.stdin.close()
            if process.wait():
                raise RuntimeError("Video encoding failed")
