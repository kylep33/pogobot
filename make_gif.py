# Draws an original little robot bouncing on a pogo stick -> pogo.gif (transparent, pixel-art)
import math
from PIL import Image, ImageDraw
W, H, S, N = 48, 84, 2, 16  # logical px, scale, frames
OUT, DARK, BODY, VISOR, EYE, STEEL = (30,30,40), (40,40,55), (30,170,100), (20,20,30), (255,240,120), (170,170,185)
frames = []
for i in range(N):
    t = i / N
    h = abs(math.sin(math.pi * t))            # 0 at ground, 1 at apex
    lift = round(h * 18)
    squash = round((1 - h) ** 4 * 4)          # spring compresses on landing
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gy = H - 2 - lift                         # foot of pogo
    # shadow
    sw = 10 - lift // 3; d.ellipse([24 - sw, H - 3, 24 + sw, H - 1], fill=(0, 0, 0, 90))
    # pogo: foot, spring, shaft, handles
    d.rectangle([23, gy - 4, 25, gy], fill=STEEL, outline=OUT)
    top = gy - 4 - (8 - squash)
    for y in range(top, gy - 4, 2): d.line([20, y, 28, y + 1], fill=DARK)
    d.rectangle([23, top - 26, 25, top], fill=STEEL, outline=OUT)
    d.rectangle([15, top - 24, 33, top - 22], fill=DARK)
    # robot body sits on foot pegs
    by = top - 4
    d.rectangle([17, by - 2, 21, by], fill=DARK); d.rectangle([27, by - 2, 31, by], fill=DARK)  # feet
    d.rectangle([18, by - 6, 20, by - 2], fill=DARK); d.rectangle([28, by - 6, 30, by - 2], fill=DARK)  # legs
    d.rounded_rectangle([15, by - 18, 33, by - 6], 3, fill=BODY, outline=OUT)
    d.rectangle([21, by - 14, 27, by - 10], fill=DARK)  # chest panel
    d.point([(22, by - 13), (24, by - 12), (26, by - 13)], fill=EYE)
    flail = round(math.sin(2 * math.pi * t * 3) * 5)  # arms flap out of sync, pure chaos
    d.line([15, by - 15, 9, by - 19 + flail], fill=OUT, width=2); d.line([33, by - 15, 39, by - 19 - flail], fill=OUT, width=2)
    # head: wide dome with visor, wobbly antenna
    hy = by - 18
    d.rounded_rectangle([11, hy - 16, 37, hy], 6, fill=BODY, outline=OUT)
    # mismatched googly eyes with pupils that jiggle; mouth hangs open, tongue out
    jig = round(math.sin(2 * math.pi * t * 4))
    d.ellipse([13, hy - 15, 23, hy - 5], fill=EYE, outline=OUT); d.ellipse([26, hy - 13, 33, hy - 6], fill=EYE, outline=OUT)
    d.rectangle([17 + jig, hy - 11, 18 + jig, hy - 10], fill=VISOR); d.rectangle([29 - jig, hy - 10, 30 - jig, hy - 9], fill=VISOR)
    d.rectangle([20, hy - 4, 28, hy - 2], fill=VISOR); d.rectangle([23, hy - 3, 26, hy + 1 + (1 if h < .3 else 0)], fill=(255, 110, 140))
    wob = round(math.sin(2 * math.pi * t * 2) * 3)
    d.line([24, hy - 16, 24 + wob, hy - 23], fill=OUT, width=1)
    d.ellipse([22 + wob, hy - 26, 26 + wob, hy - 22], fill=(255, 70, 90), outline=OUT)
    frames.append(im.resize((W * S, H * S), Image.NEAREST))
assert len(frames) == N and frames[0].getpixel((0, 0))[3] == 0
frames[0].save("pogo.gif", save_all=True, append_images=frames[1:], duration=55, loop=0, disposal=2, transparency=0)
print("ok")
