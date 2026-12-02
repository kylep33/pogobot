# Pogo Bot control panel: on/off, who bounces, pick a corner, roam the screen from that corner, and cycle characters on a timer.
import glob, os, subprocess
import gi; gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
HERE = os.path.dirname(os.path.abspath(__file__))
MODE = os.path.join(HERE, "mode")
PAT = r"^python3 .*pogobot\.py"
def running(): return subprocess.run(["pgrep", "-f", PAT], capture_output=True).returncode == 0
def stop(): subprocess.run(["pkill", "-f", PAT])
try: saved = open(MODE).read().split()
except OSError: saved = []
chars = sorted(os.path.basename(g)[:-4] for g in glob.glob(os.path.join(HERE, "*.gif")))
state = {"corner": next((m for m in saved if m in ("tl", "tr", "bl", "br")), "br"), "roam": "roam" in saved,
         "char": next((m for m in saved if m in chars), "pogo"),
         "cycle": next((int(m[6:]) for m in saved if m.startswith("cycle=") and m[6:].isdigit()), 0)}
def apply():
    with open(MODE, "w") as f: f.write(state["corner"] + (" roam" if state["roam"] else "") + " " + state["char"] + (f" cycle={state['cycle']}" if state["cycle"] else ""))
    if power.get_active():
        stop(); subprocess.Popen(["python3", os.path.join(HERE, "pogobot.py")], start_new_session=True)
win = Gtk.Window(title="Pogo Bot", border_width=12, resizable=False)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); win.add(box)
power = Gtk.ToggleButton(active=running())
def label(b): b.set_label("Robot is ON (click to turn off)" if b.get_active() else "Robot is OFF (click to turn on)")
def on_power(b):
    label(b); apply() if b.get_active() else stop()
power.connect("toggled", on_power); box.add(power)
box.add(Gtk.Label(label="Who bounces?", xalign=0))
pick = Gtk.ComboBoxText()
for c in chars: pick.append(c, c.replace("_", " ").title())  # file names use _ since the mode file is space-separated
pick.set_active_id(state["char"]); box.add(pick)
pick.connect("changed", lambda p: (state.update(char=p.get_active_id()), apply()))
box.add(Gtk.Label(label="Corner (also where roaming starts):", xalign=0))
grid = Gtk.Grid(column_spacing=6, row_spacing=6, halign=Gtk.Align.CENTER); box.add(grid)
first = None
for text, m, x, y in (("↖ Top left", "tl", 0, 0), ("Top right ↗", "tr", 1, 0), ("↙ Bottom left", "bl", 0, 1), ("Bottom right ↘", "br", 1, 1)):
    b = Gtk.RadioButton(label=text, group=first, draw_indicator=False, active=m == state["corner"]); first = first or b
    b.connect("toggled", lambda b, m=m: b.get_active() and (state.update(corner=m), apply()))
    grid.attach(b, x, y, 1, 1)
row = Gtk.Box(spacing=8); box.add(row)
row.pack_start(Gtk.Label(label="Bounce around the screen", xalign=0), True, True, 0)
roam = Gtk.Switch(active=state["roam"]); row.pack_end(roam, False, False, 0)
roam.connect("notify::active", lambda s, _p: (state.update(roam=s.get_active()), apply()))
row = Gtk.Box(spacing=8); box.add(row)
row.pack_start(Gtk.Label(label="Cycle through everyone, every", xalign=0), True, True, 0)
cyc = Gtk.Switch(active=state["cycle"] > 0, valign=Gtk.Align.CENTER)
secs = Gtk.SpinButton.new_with_range(1, 3600, 1); secs.set_value(state["cycle"] or 30)
row.pack_start(secs, False, False, 0); row.pack_start(Gtk.Label(label="sec"), False, False, 0); row.pack_end(cyc, False, False, 0)
def on_cycle(*_):
    state.update(cycle=secs.get_value_as_int() if cyc.get_active() else 0); apply()
cyc.connect("notify::active", on_cycle); secs.connect("value-changed", lambda s: cyc.get_active() and on_cycle())
label(power)  # opening the GUI leaves a running bot alone; only setting changes restart it
win.connect("destroy", Gtk.main_quit); win.show_all(); Gtk.main()
