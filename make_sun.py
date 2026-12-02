# Draws a cool quarter-sun (sunglasses, smirk, wiggling rays) for each screen corner -> sun.gif (bottom-right) + corners/sun_<corner>.gif
import math, os
from PIL import Image, ImageDraw
W = H = 70; S, N, R = 2, 24, 38
OUT, CORE, RIM, RAY, RAY2 = (60, 30, 10), (255, 205, 50), (255, 160, 30), (255, 175, 40), (255, 120, 30)
LENS, GLINT, CHEEK = (25, 25, 35), (200, 230, 255), (255, 130, 90)
RAYS = 7
os.makedirs("corners", exist_ok=True)
def frame(i, corner):
    t = i / N
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = 0 if corner[1] == "l" else W; cy = 0 if corner[0] == "t" else H  # the sun's center sits in the screen corner
    sx = 1 if corner[1] == "l" else -1; sy = 1 if corner[0] == "t" else -1  # direction from the corner into the screen
    for k in range(RAYS):
        # each ray wiggles on its own rhythm (whole cycles per loop, so the GIF loops cleanly)
        base = (k + 0.5) / RAYS * math.pi / 2
        a = base + math.sin(2 * math.pi * (t * (1 + k % 3) + k * 0.37)) * 0.07
        ln = 58 + math.sin(2 * math.pi * (t * (2 + k % 2) + k * 0.61)) * 5
        tip = (cx + sx * math.cos(a) * ln, cy + sy * math.sin(a) * ln)
        w = 0.11
        l = (cx + sx * math.cos(a - w) * (R - 2), cy + sy * math.sin(a - w) * (R - 2))
        r = (cx + sx * math.cos(a + w) * (R - 2), cy + sy * math.sin(a + w) * (R - 2))
        d.polygon([l, tip, r], fill=RAY if k % 2 else RAY2, outline=OUT)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=RIM, outline=OUT)
    d.ellipse([cx - R + 3, cy - R + 3, cx + R - 3, cy + R - 3], fill=CORE)
    # face stays upright in every corner: centered on the quarter's diagonal
    fx, fy = cx + sx * 17, 18 if corner[0] == "t" else H - 16
    m = sx  # mirror the face left/right so it looks into the screen
    for ox in (-7, 6):  # sunglasses: two lenses and a bridge
        x = fx + m * ox
        d.rounded_rectangle([min(x - 5, x + 5), fy - 6, max(x - 5, x + 5), fy], 2, fill=LENS, outline=OUT)
    d.line([fx - 2, fy - 5, fx + 1, fy - 5], fill=OUT, width=1)
    d.line([fx - m * 12, fy - 5, fx - m * 15, fy - 6], fill=OUT)  # arm toward the hidden side of the head
    g = (i * 3) % (N * 2)  # a glint slides across the lenses now and then
    if g < 12:
        gx = fx - m * 11 + m * g * 2
        d.line([gx, fy - 5, gx + 2, fy - 2], fill=GLINT)
    # smirk: one side curls up, a cheek dimple on that side
    d.line([fx - m * 5, fy + 6, fx + m * 2, fy + 6], fill=OUT)
    d.line([fx + m * 2, fy + 6, fx + m * 5, fy + 4], fill=OUT)
    d.point([fx + m * 6, fy + 3], fill=OUT)
    d.ellipse([fx + m * 7 - 2, fy + 1, fx + m * 7 + 2, fy + 3], fill=CHEEK)
    return im.resize((W * S, H * S), Image.NEAREST)
for corner in ("tl", "tr", "bl", "br"):
    fr = [frame(i, corner) for i in range(N)]
    assert len(fr) == N and fr[0].getpixel((0 if corner[1] == "r" else W * S - 1, 0 if corner[0] == "b" else H * S - 1))[3] == 0  # far corner stays transparent
    kw = dict(save_all=True, append_images=fr[1:], duration=80, loop=0, disposal=2, transparency=0)
    fr[0].save(f"corners/sun_{corner}.gif", **kw)
    if corner == "br": fr[0].save("sun.gif", **kw)
print("ok")
