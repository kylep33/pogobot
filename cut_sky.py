# Keep frames before the purple scene, flood-fill the sky away from the top/left/right edges (never the bottom, where the doghouse is).
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageSequence
src, dst, LAST, H, DARK = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
srcim = Image.open(src); out, durs = [], []
for k, f in enumerate(ImageSequence.Iterator(srcim)):
    if k > LAST: break
    durs.append(f.info.get("duration", 70)); im = f.convert("RGB"); im = im.crop((0, 3, im.width, im.height - 3)); w, h = im.size  # source has 3px black bars top and bottom
    wall = im.convert("L").point(lambda v: 255 if v >= DARK else 0)  # dark outlines stop the fill
    wall = wall.filter(ImageFilter.MinFilter(3))  # thicken outlines by 1px to seal hairline gaps
    for x, y in [(x, 0) for x in range(0, w, 3)] + [(0, y) for y in range(0, h, 3)] + [(w - 1, y) for y in range(0, h, 3)]:
        if wall.getpixel((x, y)) == 255: ImageDraw.floodfill(wall, (x, y), 128)
    sky = wall.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3))  # give back the 1px sealing ring
    a = sky.point(lambda v: 0 if v else 255)
    rgba = im.convert("RGBA"); rgba.putalpha(a)
    out.append(rgba.resize((round(w * H / h), H), Image.LANCZOS))
for f in out: f.putalpha(f.getchannel("A").point(lambda v: 255 if v > 128 else 0))
bb = [f.getbbox() for f in out]; bb = (min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb))
out = [f.crop(bb) for f in out]
assert all(f.getchannel("A").getextrema()[0] == 0 for f in out), "no transparency produced"
out[0].save(dst, save_all=True, append_images=out[1:], duration=durs, loop=0, disposal=2)
