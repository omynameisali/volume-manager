"""Volume Manager - set the volume of each app separately. By Ali Azizi."""
import ctypes
import queue
import tkinter as tk

import pystray                      # the icon next to the clock
from PIL import Image, ImageDraw    # draws that icon
from pycaw.pycaw import AudioUtilities  # talks to Windows audio

messages = queue.Queue()  # the tray icon sends "show" / "quit" through this
shown_apps = None         # app names that are on screen now


def get_apps():
    """Return {app name: [volume controls]} for apps that use sound."""
    apps = {}
    for session in AudioUtilities.GetAllSessions():
        try:
            name = session.Process.name() if session.Process else "System sounds"
        except Exception:  # the app closed while we were reading it
            continue
        apps.setdefault(name.replace(".exe", ""), []).append(session.SimpleAudioVolume)
    return apps


def add_row(name, controls):
    """One line in the window: name, slider, mute box."""
    row = tk.Frame(rows)
    row.pack(fill="x", padx=10, pady=3)
    tk.Label(row, text=name[:18], width=18, anchor="w").pack(side="left")

    def set_volume(value):
        for c in controls:
            c.SetMasterVolume(int(value) / 100, None)

    def set_mute():
        for c in controls:
            c.SetMute(muted.get(), None)

    slider = tk.Scale(row, from_=0, to=100, orient="horizontal", length=200)
    slider.set(round(controls[0].GetMasterVolume() * 100))
    slider.update()
    slider.config(command=set_volume)  # connect only after the start value
    slider.pack(side="left")

    muted = tk.BooleanVar(value=bool(controls[0].GetMute()))
    tk.Checkbutton(row, text="Mute", variable=muted, command=set_mute).pack(side="left")


def refresh(force=False):
    """Rebuild the list when an app starts or stops using sound."""
    global shown_apps
    apps = get_apps()
    if force or sorted(apps) != shown_apps:
        shown_apps = sorted(apps)
        for widget in rows.winfo_children():
            widget.destroy()
        for name in shown_apps:
            add_row(name, apps[name])


def check():
    """Runs again and again: handle tray clicks and update the list."""
    global ticks
    while not messages.empty():
        if messages.get() == "quit":
            tray.stop()
            window.destroy()
            return
        refresh(force=True)
        window.deiconify()  # show the window
        window.lift()
    ticks += 1
    if ticks % 10 == 0 and window.state() == "normal":  # every 2 seconds
        refresh()
    window.after(200, check)


def make_icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 63, 63), radius=14, fill=(40, 120, 230))
    for x, top in ((14, 34), (28, 14), (42, 24)):  # three volume bars
        d.rectangle((x, top, x + 8, 52), fill="white")
    return img


# Only one copy may run
mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "VolumeManagerMutex")
if ctypes.windll.kernel32.GetLastError() == 183:
    raise SystemExit

window = tk.Tk()
window.title("Volume Manager")
window.resizable(False, False)
window.protocol("WM_DELETE_WINDOW", window.withdraw)  # X only hides it
rows = tk.Frame(window)
rows.pack(pady=8)
window.withdraw()  # start hidden, only the tray icon

tray = pystray.Icon("volume_manager", make_icon(), "Volume Manager", pystray.Menu(
    pystray.MenuItem("Open", lambda: messages.put("show"), default=True),
    pystray.MenuItem("Quit", lambda: messages.put("quit")),
))
tray.run_detached()

ticks = 0
check()
window.mainloop()
