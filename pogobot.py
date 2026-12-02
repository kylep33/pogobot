# Always-on-top, click-through animated GIF in the bottom-right corner.
import glob, os, sys
os.environ["GDK_BACKEND"] = "x11"  # Wayland apps can't keep themselves on top; XWayland windows can
import gi; gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib
FACES_RIGHT = {"nyan_cat", "nyan_cat_fly", "snoopy_flying_ace", "mabel_leafblower_run"}  # characters drawn facing right: mirrored to face their travel direction, or inward when standing still
CORNER_FIT = {"sun"}  # drawn per corner (corners/<name>_<corner>.gif), sits flush in its corner and never roams
FLY = {"nyan_cat_fly", "mabel_leafblower_run"}  # characters that fly edge to edge along their corner's row, facing the way they travel
HERE = os.path.dirname(os.path.abspath(__file__))
try: mode = open(os.path.join(HERE, "mode")).read().split()  # written by the GUI: "<corner> [roam] [character] [cycle=SECONDS]"
except OSError: mode = []
gif = next((g for g in (os.path.join(HERE, m + ".gif") for m in mode) if os.path.isfile(g)), os.path.join(HERE, "pogo.gif"))
corner = next((m for m in mode if m in ("tl", "tr", "bl", "br")), "br")
win = Gtk.Window(type_hint=Gdk.WindowTypeHint.DOCK, decorated=False, app_paintable=True,
                 skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False)
win.set_visual(win.get_screen().get_rgba_visual())
win.set_keep_above(True); win.stick()
img = Gtk.Image(); win.add(img)
geo = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
wa = geo.get_workarea()  # stays above the panel
box, pos = [0, 0, 0, 0], [0, 0]  # L, T, R, B limits for the window's top-left corner
name, fly = [""], [5]  # current character, flying x speed
vel = [3 if corner[1] == "l" else -3, 2 if corner[0] == "t" else -2]  # roam speed: head away from the starting corner
anims = []  # [right-facing, left-facing] for FACES_RIGHT characters, else empty
def mirrored(path):
    import io; from PIL import Image, ImageOps, ImageSequence
    src = Image.open(path); fr = [ImageOps.mirror(f.convert("RGBA")) for f in ImageSequence.Iterator(src)]
    buf = io.BytesIO(); fr[0].save(buf, "GIF", save_all=True, append_images=fr[1:], duration=src.info.get("duration", 100), loop=0, disposal=2)
    ld = GdkPixbuf.PixbufLoader(); ld.write(buf.getvalue()); ld.close(); return ld.get_animation()
def face():
    if not anims: return
    dx = fly[0] if name[0] in FLY else vel[0] if "roam" in mode else 0  # moving: face the way it travels
    a = anims[dx < 0 if dx else pos[0] + anims[0].get_width() / 2 > wa.x + wa.width / 2]
    if img.get_animation() is not a: img.set_from_animation(a)
def load(path):
    name[0] = os.path.basename(path)[:-4]
    fit = name[0] in CORNER_FIT
    if fit: path = os.path.join(HERE, "corners", f"{name[0]}_{corner}.gif")
    img.set_from_file(path); w, h = img.get_animation().get_width(), img.get_animation().get_height()
    anims[:] = [img.get_animation(), mirrored(path)] if name[0] in FACES_RIGHT else []
    mx, my = (0, 0) if fit else (16, 8)
    box[:] = [wa.x + mx, wa.y + my, wa.x + wa.width - w - mx, wa.y + wa.height - h - my]
    win.resize(w, h)
    if "roam" in mode and not fit: pos[0], pos[1] = min(max(pos[0], box[0]), box[2]), min(max(pos[1], box[1]), box[3])
    else: pos[0], pos[1] = box[0] if corner[1] == "l" else box[2], box[1] if corner[0] == "t" else box[3]
    if name[0] in FLY:  # stay on the corner's row, head toward the far side
        pos[1] = box[1] if corner[0] == "t" else box[3]; fly[0] = abs(fly[0]) if pos[0] < (box[0] + box[2]) / 2 else -abs(fly[0])
    win.move(*pos); face()
    GLib.idle_add(lambda: win.resize(w, h) or win.move(*pos))  # redo once GTK has re-measured the new image, or the old size can stick
pos[:] = [wa.x + (0 if corner[1] == "l" else wa.width), wa.y + (0 if corner[0] == "t" else wa.height)]
load(gif)
cycle = next((int(m[6:]) for m in mode if m.startswith("cycle=") and m[6:].isdigit()), 0)
if cycle > 0:
    gifs = sorted(glob.glob(os.path.join(HERE, "*.gif")))
    cur = [gifs.index(gif) if gif in gifs else 0]
    def nxt():
        cur[0] = (cur[0] + 1) % len(gifs); load(gifs[cur[0]]); return True
    GLib.timeout_add_seconds(cycle, nxt)
def fly_step():
    if name[0] in FLY:
        pos[0] += fly[0]
        if not box[0] <= pos[0] <= box[2]: fly[0] = -fly[0]; pos[0] = max(box[0], min(box[2], pos[0]))
        win.move(*pos); face()
    return True
GLib.timeout_add(30, fly_step)
if "roam" in mode:
    def step():
        if name[0] in FLY or name[0] in CORNER_FIT: return True  # flyers do their own moving; corner-fit ones stay put
        for k, lo, hi in ((0, box[0], box[2]), (1, box[1], box[3])):
            pos[k] += vel[k]
            if not lo <= pos[k] <= hi: vel[k] = -vel[k]; pos[k] = max(lo, min(hi, pos[k]))
        win.move(*pos); face(); return True
    GLib.timeout_add(30, step)
css = Gtk.CssProvider(); css.load_from_data(b"window { background: transparent; }")
Gtk.StyleContext.add_provider_for_screen(win.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
win.connect("destroy", Gtk.main_quit)
win.show_all(); Gtk.main()
