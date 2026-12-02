# Draws "Bolt", an original copper robot bouncing on a pogo stick -> bolt.gif (same size/timing as pogo.gif)
import math
from PIL import Image, ImageDraw
W, H, S, N = 48, 84, 2, 16
OUT, STEEL, DARK = (25, 25, 30), (170, 170, 185), (40, 40, 55)
SHELL, SHINE, VISOR, GLOW, BODY = (205, 120, 60), (240, 170, 110), (30, 30, 45), (255, 190, 60), (120, 80, 55)
frames = []
for i in range(N):
    t = i / N
    h = abs(math.sin(math.pi * t))
    lift = round(h * 18)
    squash = round((1 - h) ** 4 * 4)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gy = H - 2 - lift
    sw = 10 - lift // 3; d.ellipse([24 - sw, H - 3, 24 + sw, H - 1], fill=(0, 0, 0, 90))
    # pogo: foot, spring, shaft, handles at chest height
    d.rectangle([23, gy - 4, 25, gy], fill=STEEL, outline=OUT)
    top = gy - 4 - (8 - squash)
    for y in range(top, gy - 4, 2): d.line([20, y, 28, y + 1], fill=DARK)
    by = top - 4                              # foot-peg level
    d.rectangle([23, by - 12, 25, top], fill=STEEL, outline=OUT)
    d.rectangle([14, by - 12, 34, by - 10], fill=DARK)
    # chunky boots on the pegs, short legs
    d.rectangle([16, by - 3, 22, by], fill=DARK); d.rectangle([26, by - 3, 32, by], fill=DARK)
    d.rectangle([18, by - 6, 20, by - 3], fill=STEEL); d.rectangle([28, by - 6, 30, by - 3], fill=STEEL)
    # barrel body with a glowing dial
    d.ellipse([16, by - 18, 32, by - 5], fill=BODY, outline=OUT)
    d.ellipse([21, by - 14, 27, by - 8], fill=GLOW, outline=OUT)
    flail = round(math.sin(2 * math.pi * t * 3) * 4)
    d.line([16, by - 13, 10, by - 9 + flail], fill=OUT, width=2); d.line([32, by - 13, 38, by - 9 - flail], fill=OUT, width=2)
    # round copper head with one wide visor eye, grill mouth, ear bolts
    hy = by - 18
    d.ellipse([12, hy - 20, 36, hy + 1], fill=SHELL, outline=OUT)
    d.arc([15, hy - 18, 26, hy - 8], 190, 260, fill=SHINE, width=2)
    d.rectangle([9, hy - 12, 12, hy - 7], fill=STEEL, outline=OUT); d.rectangle([36, hy - 12, 39, hy - 7], fill=STEEL, outline=OUT)
    d.rounded_rectangle([15, hy - 13, 33, hy - 7], 3, fill=VISOR, outline=OUT)
    scan = 17 + round((math.sin(2 * math.pi * t) + 1) * 6)  # eye light sweeps side to side
    d.rectangle([scan, hy - 11, scan + 2, hy - 9], fill=GLOW)
    for x in range(20, 29, 2): d.line([x, hy - 4, x, hy - 2], fill=OUT)
    # stubby antenna with a blinking light
    d.line([24, hy - 20, 24, hy - 25], fill=OUT)
    d.ellipse([22, hy - 28, 26, hy - 24], fill=GLOW if i % 8 < 4 else (120, 90, 40), outline=OUT)
    frames.append(im.resize((W * S, H * S), Image.NEAREST))
assert len(frames) == N and frames[0].getpixel((0, 0))[3] == 0
frames[0].save("bolt.gif", save_all=True, append_images=frames[1:], duration=55, loop=0, disposal=2, transparency=0)
print("ok")
