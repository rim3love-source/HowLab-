"""Draws the captions and wheel speeds on the rendered frames."""
import sys, glob, os, json
from PIL import Image, ImageDraw, ImageFont
from scenes import state

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
big, mid = ImageFont.truetype(FONT, 34), ImageFont.truetype(FONT, 32)
timeline = json.load(open("timeline.json"))
from scenes import LINES

def box(d, cx, cy, text, font, fg, bg):
    b = d.multiline_textbbox((cx, cy), text, font=font, anchor="mm", align="center")
    d.rounded_rectangle((b[0] - 20, b[1] - 16, b[2] + 20, b[3] + 16), 18, fill=bg)
    d.multiline_text((cx, cy), text, font=font, fill=fg, anchor="mm", align="center")

def caption(d, t, idx):
    """A few words at a time; the word being spoken is dark, the rest grey."""
    start, end = timeline[idx]
    words = LINES[idx].split()
    weights = [len(w) + 2 for w in words]
    pos = min((t - start) / max(end - 0.7 - start, 0.1), 0.999) * sum(weights)
    now, acc = 0, 0
    for now, w in enumerate(weights):
        acc += w
        if acc > pos:
            break
    group = words[now // 3 * 3: now // 3 * 3 + 3]
    widths = [d.textlength(w + " ", font=big) for w in group]
    x = 360 - (sum(widths) - d.textlength(" ", font=big)) / 2
    d.rounded_rectangle((x - 22, 1066, 720 - x + 22, 1134), 20, fill="white")
    for k, (w, width) in enumerate(zip(group, widths)):
        color = (30, 28, 40) if now // 3 * 3 + k <= now else (150, 148, 158)
        d.text((x, 1100), w, font=big, fill=color, anchor="lm")
        x += width

frames = sorted(glob.glob(os.path.join(sys.argv[1], "*.png")))
assert frames, "no frames"
for i, path in enumerate(frames):
    t = i / 24
    idx = max(k for k, (s, _) in enumerate(timeline) if t >= s)
    speeds = state(t, timeline)["speeds"]
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    box(d, 360, 90, "THE CAR DIFFERENTIAL", big, "white", (30, 28, 40))
    box(d, 360, 162, "why two wheels, two speeds?", mid, "white", (214, 92, 92))
    if speeds:
        box(d, 160, 300, f"LEFT\n{speeds[0]}%", mid, "white", (214, 72, 70))
        box(d, 560, 300, f"RIGHT\n{speeds[1]}%", mid, "white", (200, 115, 20))
    caption(d, t, idx)
    im.save(path)
