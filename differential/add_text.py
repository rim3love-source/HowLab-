"""Arabic titles (Blender does not shape Arabic, so they are drawn with Pillow)."""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont, features

assert features.check("raqm"), "Pillow has no Arabic shaping (install libfribidi0)"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def label(d, y, text, size, fg, bg):
    kw = dict(font=ImageFont.truetype(FONT, size), direction="rtl", language="ar", anchor="mm")
    b = d.textbbox((270, y), text, **kw)
    d.rounded_rectangle((b[0] - 15, b[1] - 10, b[2] + 15, b[3] + 10), 14, fill=bg)
    d.text((270, y), text, fill=fg, **kw)

frames = sorted(glob.glob(os.path.join(sys.argv[1], "*.png")))
assert frames, "no frames"
for n, path in enumerate(frames):
    t = 5 + n / 24
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    label(d, 80, "داخل الترس التفاضلي", 30, "white", (30, 28, 40))
    text = ("طريق مستقيم: سرعتان متساويتان" if t < 6.4
            else "منعطف: عجلة تبطئ والأخرى تسرع")
    label(d, 840, text, 26, (30, 28, 40), "white")
    im.save(path)
