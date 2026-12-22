import csv
import math
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from model import coverage, np, paper, profile, sweep, water

W, H, FPS, SECONDS = 1920, 1080, 24, 53
BG, PANEL, GRID = "#06121e", "#0c2031", "#18354a"
FG, DIM, AQUA, GOLD, RED = "#f2f8ff", "#9bb9ce", "#56e6d2", "#ffd28b", "#ff806c"
BLUE = "#4abaff"
x, y, length = profile(.4)
env, touch = paper(y, .2)
rows = np.array(list(sweep()))
delta = rows[:, 4] - rows[:, 3]
with Path(__file__).with_name("data").joinpath("glove-study.csv").open() as f:
    study = list(csv.DictReader(f))
means = [float(row["mean_cfu_per_glove"]) for row in study]
reduction = 100 * (1 - means[1] / means[0])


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


def opening(im, t):
    zoom = ease((t - 2.1) / 1.6)
    bend = ease((t - 3.55) / 1.05)
    scale = (1 + 7 * zoom) * (1 - .08 * (1 - ease(t / .45)))
    cx = 960 - 330 * (1 - zoom)
    cy = 516 + 165 * (scale - 1 + zoom)
    if t < 2.1:
        for r in (337, 356):
            d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=GRID, width=2)
        text(1085, 343, "Water or Wipe (WoW)", 77, FG, bold=True)
        text(1085, 468, "The skin around the anus", 49)
        text(1085, 535, "has folds.", 49)
        text(1085, 665, "Which reaches deeper?", 54, AQUA, bold=True)
        text(1085, 737, "Bidet or paper?", 38, DIM)
    orange = "#dc7956"
    r = 107 * scale
    d.ellipse((cx-r, cy-r, cx+r, cy+r), orange)
    for j, radius in enumerate([301, 275, 310, 293, 271, 304, 289, 311, 281, 296, 276, 308]):
        a = -math.pi / 2 + (j + .5) * math.pi / 6
        def point(u, v):
            return (cx + scale * (u * math.cos(a) - v * math.sin(a)),
                    cy + scale * (u * math.sin(a) + v * math.cos(a)))
        d.polygon([point(52, -37), point(radius-8, -25), point(radius, 15),
                   point(radius-7, 27), point(52, 37)], orange)
        d.line([point(68, 0), point(radius-24, 0)], "#f7a47d", max(2, int(3 * scale)))
    hole = scale * (50 - 9 * math.sin(math.pi * ease(t / 1.4)))
    d.ellipse((cx-hole, cy-hole, cx+hole, cy+hole), BG, "#ffb793", int(4 * scale))
    if t > .85:
        mid = cy - 165 * scale
        width = 47.5 * scale * ease((t - .85) / .5)
        if t < 2.1:
            d.ellipse((cx-72, mid-72, cx+72, mid+72), outline=AQUA, width=3)
        if bend:
            im.paste(Image.blend(im, Image.new("RGB", (W, H), BG), bend))
        curve = [(cx + width * (2*i/300-1),
                  mid + bend * (304 * math.sin(math.pi*i/300)**2 - 152)) for i in range(301)]
        d.line(curve, AQUA, 7)
        for a, b in curve[::300]:
            d.ellipse((a-11,b-11,a+11,b+11), FG)
        if bend > .5:
            for a,b in curve[::10]:
                d.ellipse((a-6,b-6,a+6,b+6), RED)
            text(960, 264, "One fold, seen from the side", 54, FG, "mm", True)
    return "Sphincter and surrounding skin" if t < 2.1 else "Zooming into one fold", (
        "Those ridges create grooves that a flat wipe can miss." if t < 2.1
        else "Let’s follow a slice from one ridge to the next.")


def handheld(t):
    for i, angle in enumerate((0, 30, 55)):
        left = 52 + 612 * i
        color = AQUA if angle == 30 else DIM
        reach = coverage(water(x, y, angle)[1], length)
        d.rounded_rectangle((left, 157, left + 586, 896), 18, PANEL, color if angle == 30 else GRID, 3)
        text(left + 32, 221, f"{angle}°", 62, color, bold=True)
        text(left + 552, 220, "Best of these three" if angle == 30 else "From vertical", 30, color, "rm", True)
        cx, cy = left + 212, 358
        radians = math.radians(angle)
        vx, vy = math.sin(radians), math.cos(radians)
        hx, hy = cx + 324 * vx, cy + 324 * vy
        curve = [(cx + k, cy + 20.4 * (1 - math.cos(k * math.pi / 51))) for k in range(-153, 154)]
        d.polygon([(cx-153, 293), (cx+153, 293)] + curve[::-1], "#244a65")
        d.line(curve, "#99bed8", 4)
        for j in range(10):
            d.line((cx, cy+35+j*33, cx, cy+49+j*33), "#a67250", 3)
        for j in range(3):
            drop = cy + 45 + (t * 115 + j * 99) % (199 if angle == 0 else 290)
            d.ellipse((cx-7, drop-10, cx+7, drop+10), GOLD)
        hit = next((h for h in range(246, 0, -1)
                    if h * vy < 20.4 * (1 - math.cos(h * vx * math.pi / 51))), 0)
        for j in range(7):
            h = hit + (j * 34 - t * 175) % (228 - hit)
            d.line((cx+h*vx, cy+h*vy, cx+(h+19)*vx, cy+(h+19)*vy), BLUE, 6)
        if hit:
            ax, ay = cx + hit * vx, cy + hit * vy
            d.ellipse((ax-9, ay-9, ax+9, ay+9), RED)
        if angle:
            d.arc((cx-86, cy-86, cx+86, cy+86), 90-angle, 90, AQUA, 4)
        d.line((cx+247*vx, cy+247*vy, hx, hy), "#c1dbea", 25)
        d.line((hx, hy, hx, hy+49), "#63859d", 29)
        d.rounded_rectangle((hx-42, hy-22, hx+33, hy+38), 16, "#4c7998")
        for finger in range(4):
            top = hy - 22 + finger * 15
            d.rounded_rectangle((hx-9, top, hx+42, top+14), 7, "#a3c7dd", PANEL, 2)
        d.line((hx-32, hy-6, hx+4, hy-28), "#a3c7dd", 16)
        if i == 2:
            text(hx, hy+80, "Hand", 24, DIM, "mm")
        else:
            text(hx+58, hy+6, "Hand", 24, DIM)
        text(left + 293, 781, f"{reach:.0f}% direct reach", 42, color, "mm", True)
        text(left + 293, 845, ("Hand below runoff", "Hand off the drip line", "Ridge blocks the spray")[i], 31, FG, "mm")


def glove_study(elapsed):
    text(88, 213, "Average colony-forming units per wiping glove", 51, FG, bold=True)
    text(88, 291, "The same 32 participants used four layers of toilet paper in both conditions.", 38, DIM)
    for i, (row, value, color) in enumerate(zip(study, means, (GOLD, AQUA))):
        top = 397 + 192 * i
        text(90, top, row["condition"], 42, FG, bold=True)
        text(1110, top, f"{value:,.1f}", 42, color, "rm", True)
        d.rectangle((90, top+47, 1110, top+106), GRID)
        width = 1020 * value / means[0] * ease((elapsed - i * .55) / .8)
        if width > 0:
            d.rectangle((90, top+47, 90+width, top+106), color)
    if elapsed >= 1.4:
        text(1505, 474, f"{reduction:.1f}%", 150, AQUA, "mm", True)
        text(1505, 604, "lower mean count", 48, FG, "mm", True)
        text(1505, 671, "after rinsing first", 44, DIM, "mm")
    d.line((90, 790, 1830, 790), GRID, 3)
    text(90, 853, "Journal of Water and Health  /  2022", 34, DIM)
    text(1830, 853, f"PMID  {study[0]['pmid']}", 34, DIM, "rm")


def frame(time):
    global d
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    t = time - 5 if time < 32 else time - 14
    if t < 0:
        heading, caption = opening(im, time)
        d.rectangle((0, 0, W, 119), BG)
        d.rectangle((0, 914, W, H), BG)
    elif t < 5:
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
    elif time < 32:
        heading = "Handheld bidet: three angles"
        handheld(time - 23)
        caption = ("At 0°, runoff could fall on a hand directly below the fold." if time < 26
                   else "At 30°, the hand moves aside and the spray still reaches the whole fold."
                   if time < 29 else "At 55°, reach falls to 51% in this example. Runoff is illustrative.")
    elif t < 25:
        heading = "672 comparisons across six fold depths"
        grid(t - 18)
        caption = "These counts depend on the settings we chose. They are not real-world odds."
    elif t < 32:
        heading = "What reached the wiping glove?"
        glove_study(t - 25)
        caption = "Researchers measured microbes on gloves, not residue left on skin."
    else:
        heading = "Everyday winner: bidet, then pat dry"
        mesh(t)
        text(1022, 237, "Best for everyday cleaning", 39, DIM)
        text(1022, 341, "Bidet first.", 91, AQUA, bold=True)
        if t >= 32.5:
            text(1022, 447, "Pat dry with paper.", 76, GOLD, bold=True)
        if t >= 33:
            text(1022, 563, "Then wash your hands with soap.", 43, bold=True)
        d.line((1022, 636, 1840, 636), GRID, 3)
        text(1022, 703, "The model measures direct reach only.", 39)
        text(1022, 767, "It skips runoff, skin motion, friction", 38, DIM)
        text(1022, 820, "and how strongly residue sticks.", 38, DIM)
        caption = "A gentle rinse helps lift residue with less rubbing."
    text(54, 69, "Water or wipe?", 52, bold=True)
    text(505, 70, heading, 39, FG)
    label = ("ILLUSTRATION" if 23 <= time < 32 else "2D MODEL" if time < 39
             else "HUMAN STUDY" if time < 46 else "VERDICT")
    text(1864, 71, f"WoW   /   {label}", 27, AQUA, "rm", True)
    d.line((54, 118, 1865, 118), GRID, 2)
    text(960, 988, caption, 41, FG, "mm", True)
    d.rectangle((0, 1073, W * time / SECONDS, H), AQUA)
    return im


def soundtrack(path):
    rate = 44100
    track = np.zeros(SECONDS * rate)
    def tap(at, freq, gain):
        start = round(at * rate)
        u = np.arange(int(rate * .65)) / rate
        phase = 2 * np.pi * freq * u
        envelope = np.sin(np.minimum(1, u / .035) * np.pi / 2) ** 2
        envelope *= np.exp(-u / .125) * np.minimum(1, (.65 - u) / .06)
        track[start:start + len(u)] += gain * envelope * (np.sin(phase) + .12 * np.sin(2 * phase))

    for at in (0, 2.1, 5, 10, 16, 23, 32, 39, 46):
        tap(at, 220, .21)
        tap(at + .13, 330, .09)
    for at in (.85, 3.7, 8.25, 13.7, 19, 26, 29, 34.4, 40.4, 46.5, 47, 52.25):
        tap(at, 293.66, .14)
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
