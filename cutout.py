# Cut white background out of a GIF (flood fill from borders), add white outline, scale. usage: cutout.py in.gif out.gif height
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageSequence
src, dst, H = sys.argv[1], sys.argv[2], int(sys.argv[3])
KEY, out = (255, 0, 255), []
dur = Image.open(src).info.get("duration", 80)
for fr in ImageSequence.Iterator(Image.open(src)):
    im = fr.convert("RGB"); w, h = im.size
    for x, y in [(x, y) for x in range(0, w, 4) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 4) for x in (0, w - 1)]:
        if min(im.getpixel((x, y))) > 225: ImageDraw.floodfill(im, (x, y), KEY, thresh=40)
    mask = Image.new("L", im.size, 0); px, mp = im.load(), mask.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] != KEY: mp[x, y] = 255
    rgba = im.convert("RGBA"); rgba.putalpha(mask)
    s = H / h; rgba = rgba.resize((round(w * s), H), Image.LANCZOS)
    a = rgba.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    ring = a.filter(ImageFilter.MaxFilter(5))
    canvas = Image.new("RGBA", rgba.size, (0, 0, 0, 0)); canvas.paste((255, 255, 255, 255), mask=ring)
    canvas.paste(rgba, mask=a); out.append(canvas)
bbox = out[0].getbbox()
for f in out[1:]: b = f.getbbox(); bbox = (min(bbox[0], b[0]), min(bbox[1], b[1]), max(bbox[2], b[2]), max(bbox[3], b[3]))
out = [f.crop(bbox) for f in out]
assert all(f.getchannel("A").getextrema()[0] == 0 for f in out), "no transparency produced"
out[0].save(dst, save_all=True, append_images=out[1:], duration=dur, loop=0, disposal=2)
