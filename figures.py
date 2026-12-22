import csv
from pathlib import Path

from PIL import Image, ImageDraw

from model import np, sweep
from render import AQUA, BG, DIM, FG, GOLD, GRID, SECONDS, font, frame


def cover():
    symbol = frame(.75).crop((250, 136, 1010, 896))
    im = Image.new("RGB", (1280, 640), BG)
    im.paste(symbol.resize((540, 540), Image.Resampling.LANCZOS), (42, 50))
    draw = ImageDraw.Draw(im)
    draw.text((636, 265), "WoW", FG, font=font(178, True), anchor="lm")
    draw.text((641, 415), "Water or Wipe?", AQUA, font=font(72, True), anchor="lm")
    im.save("media/cover.png")


def sensitivity(rows):
    _, _, angle, paper, water = rows.T
    with open("data/angle-bands.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["min_deg", "max_deg", "water_farther", "paper_farther", "equal"])
        for low, high in [(0, 30), (35, 40), (45, 75), (0, 75)]:
            group = (angle >= low) & (angle <= high)
            diff = (water - paper)[group]
            out.writerow([low, high, sum(diff > 0), sum(diff < 0), sum(diff == 0)])


def convergence(rows):
    with open("data/resolution.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["samples", "max_paper_change_pp", "max_water_change_pp", "changed_outcomes"])
        for n in (250, 500, 2000):
            other = np.array(list(sweep(n)))
            errors = np.abs(other[:, 3:] - rows[:, 3:]).max(axis=0)
            flips = np.sign(other[:, 4] - other[:, 3]) != np.sign(rows[:, 4] - rows[:, 3])
            out.writerow([n, *errors, flips.sum()])


def curves(rows):
    im = Image.new("RGB", (1600, 950), BG)
    draw = ImageDraw.Draw(im)

    def label(x, y, s, size=26, color=FG, anchor="lm", bold=False):
        draw.text((x, y), s, color, font=font(size, bold), anchor=anchor)

    label(58, 68, "When does the spray lose its advantage?", 55, bold=True)
    label(60, 137, "Surface length reached (%) at a fixed paper tip radius of 0.20 pitch", 32, DIM)
    label(1190, 136, "●  Water", 31, AQUA)
    label(1375, 136, "●  Paper", 31, GOLD)
    for i in range(6):
        depth = (i + 1) / 10
        data = rows[(rows[:, 0] == depth) & (rows[:, 1] == .2)]
        left, top = 100 + (i % 3) * 510, 255 + (i // 3) * 332
        label(left, top - 44, f"Depth / pitch   {depth:.2f}", 30, bold=True)
        for pct in (0, 50, 100):
            py = top + 2 * (100 - pct)
            draw.line((left, py, left + 416, py), GRID, 2)
            label(left-12, py, str(pct), 22, DIM, "rm")
        for a in range(0, 76, 15):
            label(left + a * 416 / 75, top + 230, f"{a}°", 22, DIM, "mm")
        for col, color in ((4, AQUA), (3, GOLD)):
            pts = [(left + a * 416 / 75, top + 2 * (100 - value))
                   for a, value in data[:, [2, col]]]
            draw.line(pts, color, 5)
            if col == 4:
                for px, py in pts:
                    draw.ellipse((px-6, py-6, px+6, py+6), color)
    label(800, 894, "Spray angle from vertical     /     Each dot is a tested angle, not a recommended setting.", 29, DIM, "mm")
    im.save("media/angle-curves.png")


if __name__ == "__main__":
    Path("media").mkdir(exist_ok=True)
    cover()
    base = np.array(list(sweep()))
    sensitivity(base)
    convergence(base)
    curves(base)
    for name, t in [("slice", 6), ("vertical", 15), ("angled", 21), ("handheld", 27), ("grid", 36), ("study", 43)]:
        frame(t).resize((1440, 810), Image.Resampling.LANCZOS).save(f"media/{name}.png")
    frames = [frame(t).resize((800, 450), Image.Resampling.LANCZOS)
              for t in np.arange(0, SECONDS, .125)]
    frames[0].save("media/preview.webp", save_all=True, append_images=frames[1:],
                   duration=125, loop=0, quality=78, method=3)
