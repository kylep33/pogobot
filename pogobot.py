# Always-on-top, click-through animated GIF in the bottom-right corner.
import os, sys
os.environ["GDK_BACKEND"] = "x11"  # Wayland apps can't keep themselves on top; XWayland windows can
import gi; gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk
HERE = os.path.dirname(os.path.abspath(__file__))
try: mode = open(os.path.join(HERE, "mode")).read().split()  # written by the GUI: "<corner> [roam] [character]"
except OSError: mode = []
gif = next((g for g in (os.path.join(HERE, m + ".gif") for m in mode) if os.path.isfile(g)), os.path.join(HERE, "pogo.gif"))
corner = next((m for m in mode if m in ("tl", "tr", "bl", "br")), "br")
win = Gtk.Window(type_hint=Gdk.WindowTypeHint.DOCK, decorated=False, app_paintable=True,
                 skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False)
win.set_visual(win.get_screen().get_rgba_visual())
win.set_keep_above(True); win.stick()
img = Gtk.Image.new_from_file(gif); win.add(img)
w, h = img.get_animation().get_width(), img.get_animation().get_height()
geo = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
wa = geo.get_workarea()  # stays above the panel
L, T, R, B = wa.x + 16, wa.y + 8, wa.x + wa.width - w - 16, wa.y + wa.height - h - 8
pos = [L if corner[1] == "l" else R, T if corner[0] == "t" else B]
win.move(*pos)
if "roam" in mode:
    vel = [3 if corner[1] == "l" else -3, 2 if corner[0] == "t" else -2]  # head away from the starting corner
    def step():
        for k, lo, hi in ((0, L, R), (1, T, B)):
            pos[k] += vel[k]
            if not lo <= pos[k] <= hi: vel[k] = -vel[k]; pos[k] = max(lo, min(hi, pos[k]))
        win.move(*pos); return True
    from gi.repository import GLib; GLib.timeout_add(30, step)
css = Gtk.CssProvider(); css.load_from_data(b"window { background: transparent; }")
Gtk.StyleContext.add_provider_for_screen(win.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
win.connect("destroy", Gtk.main_quit)
win.show_all(); Gtk.main()
