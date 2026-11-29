"""Run a bounded Windows desktop activity demo."""
import ctypes
from ctypes import wintypes
from pathlib import Path
import random
import sys
import time
import tkinter as tk
from tkinter import ttk
import webbrowser

from windows_apps import open_code, open_teams


BROWSER_DEMO = Path(__file__).resolve().with_name("browser_demo.html")


class Demo:
    def __init__(self, root, user32):
        self.root = root
        self.user32 = user32
        self.deadline = 0.0
        self.timer = None
        self.paused = False
        self.minutes = tk.StringVar(value="5")
        self.status = tk.StringVar(value="Ready")
        self.open_apps = tk.BooleanVar(value=True)

        root.title("ApneAap")
        root.geometry("620x480")
        root.minsize(500, 400)
        panel = ttk.Frame(root, padding=16)
        panel.pack(fill="both", expand=True)
        controls = ttk.Frame(panel)
        controls.pack(fill="x")
        ttk.Label(controls, text="Minutes").pack(side="left")
        ttk.Spinbox(controls, from_=1, to=60, width=4,
                    textvariable=self.minutes).pack(side="left", padx=6)
        self.start_button = ttk.Button(controls, text="Start", command=self.start)
        self.start_button.pack(side="left")
        self.pause_button = ttk.Button(controls, text="Pause", command=self.toggle_pause)
        self.pause_button.pack(side="left", padx=6)
        self.stop_button = ttk.Button(controls, text="Stop", command=self.stop)
        self.stop_button.pack(side="left")
        ttk.Checkbutton(panel, text="Open Teams, browser demo, and VS Code on Start",
                        variable=self.open_apps).pack(anchor="w", pady=8)
        ttk.Label(panel, textvariable=self.status).pack(anchor="w")

        self.items = tk.Listbox(panel, exportselection=False)
        self.items.pack(fill="both", expand=True, pady=8)
        for number in range(1, 101):
            self.items.insert("end", f"Practice item {number}")

        ttk.Label(panel, text="Activity log").pack(anchor="w")
        self.log = tk.Listbox(panel, height=5, takefocus=False)
        self.log.pack(fill="x")
        root.bind("<Escape>", lambda _event: self.stop())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.set_controls(False)

    def set_controls(self, running):
        self.start_button.configure(state="disabled" if running else "normal")
        state = "normal" if running else "disabled"
        self.pause_button.configure(state=state, text="Pause")
        self.stop_button.configure(state=state)

    def record(self, message):
        self.log.insert("end", message)
        if self.log.size() > 100:
            self.log.delete(0)
        self.log.see("end")

    def launch_apps(self):
        def open_browser():
            if not BROWSER_DEMO.is_file():
                raise OSError("browser_demo.html is missing")
            if not webbrowser.open(BROWSER_DEMO.as_uri(), new=2):
                raise OSError("default browser could not be launched")

        for name, launch in (
            ("Teams", open_teams),
            ("Browser", open_browser),
            ("VS Code", lambda: open_code(BROWSER_DEMO.with_name("README.md"))),
        ):
            try:
                launch()
            except (OSError, webbrowser.Error) as error:
                self.record(f"{name} launch failed ({error})")
            else:
                self.record(f"{name} launch requested")

    def start(self):
        try:
            minutes = int(self.minutes.get())
            if not 1 <= minutes <= 60:
                raise ValueError
        except ValueError:
            self.status.set("Enter a whole number from 1 to 60.")
            return
        self.paused = False
        self.deadline = time.monotonic() + minutes * 60
        self.set_controls(True)
        self.status.set("Running when ApneAap is in front")
        self.record(f"Started a {minutes}-minute run")
        if self.open_apps.get():
            self.launch_apps()
        self.schedule()

    def schedule(self):
        remaining_ms = max(1, int((self.deadline - time.monotonic()) * 1000))
        self.timer = self.root.after(min(remaining_ms, random.randint(1500, 5000)),
                                     self.tick)

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.configure(text="Resume" if self.paused else "Pause")
        self.status.set("Paused" if self.paused else "Running when ApneAap is in front")
        self.record(self.status.get())

    def stop(self, message="Stopped"):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        if self.deadline:
            self.deadline = 0.0
            self.status.set(message)
            self.record(message)
            self.set_controls(False)

    def close(self):
        self.stop()
        self.root.destroy()

    def tick(self):
        self.timer = None
        if time.monotonic() >= self.deadline:
            self.stop("Time limit reached")
            return
        top = self.user32.GetAncestor(self.root.winfo_id(), 2)
        if not self.paused and top and self.user32.GetForegroundWindow() == top:
            self.perform_action()
        if self.deadline:
            self.schedule()

    def perform_action(self):
        if self.items.winfo_width() < 40 or self.items.winfo_height() < 40:
            return
        x = random.randint(10, self.items.winfo_width() - 10)
        y = random.randint(10, self.items.winfo_height() - 10)
        if not self.user32.SetCursorPos(self.items.winfo_rootx() + x,
                                       self.items.winfo_rooty() + y):
            self.stop("Windows could not move the cursor")
            return
        action = random.choice(("move", "click", "scroll"))
        if action == "click":
            index = self.items.nearest(y)
            self.items.selection_clear(0, "end")
            self.items.selection_set(index)
            self.record(f"Selected practice item {index + 1}")
        elif action == "scroll":
            directions = [-1, 1]
            first, last = self.items.yview()
            if first == 0:
                directions.remove(-1)
            if last == 1 and -1 in directions:
                directions.remove(1)
            distance = random.choice(directions) * random.randint(1, 4)
            self.items.yview_scroll(distance, "units")
            self.record(f"Scrolled {'down' if distance > 0 else 'up'}")
        else:
            self.record("Moved the cursor")


def practice_main():
    if sys.platform != "win32":
        sys.exit("ApneAap requires Windows 10 or 11.")
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.SetProcessDPIAware()
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND
    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    user32.SetCursorPos.restype = wintypes.BOOL
    root = tk.Tk()
    Demo(root, user32)
    root.mainloop()


if __name__ == "__main__":
    if sys.argv[1:] == ["--practice"]:
        practice_main()
    else:
        from app_cycle import main

        main()
