# Draws an emperor penguin bouncing on a pogo stick -> bolt.gif (same size/timing as pogo.gif)
import math
from PIL import Image, ImageDraw
W, H, S, N = 48, 84, 2, 16
OUT, STEEL, DARK = (25, 25, 30), (170, 170, 185), (40, 40, 55)
BLACK, WHITE, BEAK, SHINE, GOLD = (35, 40, 55), (245, 245, 250), (250, 150, 40), (90, 100, 125), (255, 200, 40)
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
    # orange feet on the pegs, stubby legs hidden by the round body
    d.ellipse([15, by - 3, 22, by], fill=BEAK, outline=OUT); d.ellipse([26, by - 3, 33, by], fill=BEAK, outline=OUT)
    # round black body with white belly
    d.ellipse([13, by - 22, 35, by - 1], fill=BLACK, outline=OUT)
    d.ellipse([17, by - 18, 31, by - 3], fill=WHITE)
    flail = round(math.sin(2 * math.pi * t * 3) * 4)  # flippers flap for balance
    d.polygon([(14, by - 16), (7, by - 9 + flail), (15, by - 10)], fill=BLACK, outline=OUT)
    d.polygon([(34, by - 16), (41, by - 9 - flail), (33, by - 10)], fill=BLACK, outline=OUT)
    # head: black with white face patches, blinking eyes, orange beak
    hy = by - 20
    d.ellipse([14, hy - 18, 34, hy + 1], fill=BLACK, outline=OUT)
    d.ellipse([17, hy - 13, 24, hy - 4], fill=WHITE); d.ellipse([24, hy - 13, 31, hy - 4], fill=WHITE)
    if i % 16 < 14:
        d.rectangle([20, hy - 10, 21, hy - 8], fill=OUT); d.rectangle([26, hy - 10, 27, hy - 8], fill=OUT)
    else:
        d.line([19, hy - 9, 22, hy - 9], fill=OUT); d.line([25, hy - 9, 28, hy - 9], fill=OUT)
    # spiky yellow brow plumes sweeping back from above the eyes; they droop when it lands
    droop = round((1 - h) * 3)
    for dy, dx, ty in ((-16, 8, -20), (-15, 10, -16), (-14, 9, -12)):
        y0, y1 = hy + dy, hy + ty + droop
        d.line([19, y0, 19 - dx, y1], fill=GOLD, width=2); d.line([29, y0, 29 + dx, y1], fill=GOLD, width=2)
    d.ellipse([19, by - 19, 29, by - 15], fill=(255, 235, 150))
    d.polygon([(21, hy - 6), (27, hy - 6), (24, hy - 2)], fill=BEAK, outline=OUT)
    d.arc([16, hy - 17, 24, hy - 9], 190, 260, fill=SHINE, width=1)
    frames.append(im.resize((W * S, H * S), Image.NEAREST))
assert len(frames) == N and frames[0].getpixel((0, 0))[3] == 0
frames[0].save("penguin.gif", save_all=True, append_images=frames[1:], duration=55, loop=0, disposal=2, transparency=0)
print("ok")
