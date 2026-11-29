"""Cycle through real application windows on an unlocked Windows desktop."""
import argparse
import ctypes
from ctypes import wintypes
from pathlib import Path
import sys
import time
import webbrowser

from windows_apps import open_code, open_teams


PROJECT = Path(__file__).resolve().parent
BROWSERS = {"chrome.exe", "msedge.exe", "firefox.exe", "brave.exe",
            "opera.exe", "vivaldi.exe", "arc.exe"}
TEAMS = {"ms-teams.exe", "teams.exe", "msteams.exe"}
EDITORS = {"code.exe", "code - insiders.exe"}
HOTKEY_ID = 1
WM_HOTKEY = 0x0312


class StopCycle(Exception):
    """The user stopped the cycle or the time limit elapsed."""


class Run:
    def __init__(self, minutes, desktop, keyboard, psutil):
        self.deadline = time.monotonic() + minutes * 60
        self.desktop = desktop
        self.keyboard = keyboard
        self.psutil = psutil
        self.teams_launch_mode = None
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.user32.GetForegroundWindow.restype = wintypes.HWND

    def check(self):
        message = wintypes.MSG()
        if self.user32.PeekMessageW(ctypes.byref(message), None, WM_HOTKEY,
                                   WM_HOTKEY, 1) or time.monotonic() >= self.deadline:
            raise StopCycle

    def wait(self, seconds):
        until = time.monotonic() + seconds
        while True:
            self.check()
            remaining = until - time.monotonic()
            if remaining <= 0:
                return
            time.sleep(min(remaining, 0.1))

    def find_window(self, executables, title_part):
        for window in self.desktop(backend="win32").windows():
            if title_part.casefold() not in window.window_text().casefold():
                continue
            try:
                executable = self.psutil.Process(window.process_id()).name()
            except self.psutil.Error:
                continue
            if executable.casefold() in executables:
                return window
        return None

    def open_window(self, label, executables, title_part, launch, fallback=None):
        def locate():
            window = self.find_window(executables, title_part)
            if window is None and fallback:
                window = self.find_window(*fallback)
            return window

        self.check()
        window = locate()
        if window is None:
            launch()
            for _ in range(20):
                self.wait(0.5)
                window = locate()
                if window is not None:
                    break
        if window is None:
            print(f"{label}: matching window did not appear.", flush=True)
            return None
        window.set_focus()
        self.wait(0.3)
        if self.user32.GetForegroundWindow() != window.handle:
            print(f"{label}: Windows did not switch focus.", flush=True)
            return None
        print(f"{label}: window in front.", flush=True)
        return window

    def keys(self, window, sequence):
        self.check()
        if self.user32.GetForegroundWindow() != window.handle:
            print("Focus changed. Skipping the remaining inputs for this window.",
                  flush=True)
            return False
        self.keyboard.send_keys(sequence, pause=0.03, vk_packet=False)
        return True

    def teams(self, chat, dwell):
        def launch():
            if self.teams_launch_mode is None:
                self.teams_launch_mode = open_teams()
                print(f"Teams: opened the {self.teams_launch_mode} app.", flush=True)

        window = self.open_window("Teams", TEAMS, "Teams", launch,
                                  fallback=(BROWSERS, "Microsoft Teams"))
        if window is None and self.teams_launch_mode == "web":
            print("Teams: finish signing in to the Teams tab and leave it visible "
                  "so ApneAap can find the window on the next cycle.", flush=True)
        if window is None:
            return
        if chat:
            try:
                teams_window = self.desktop(backend="uia").window(handle=window.handle)
                matches = [
                    item for item in teams_window.descendants()
                    if item.element_info.control_type in {"TreeItem", "ListItem"}
                    and item.window_text().casefold() == chat.casefold()
                ]
                self.check()
                if len(matches) == 1 and self.user32.GetForegroundWindow() == window.handle:
                    matches[0].iface_selection_item.Select()
                    print("Teams: selected the configured chat.", flush=True)
                else:
                    print("Teams: chat selection skipped. Keep one exact match visible.",
                          flush=True)
            except StopCycle:
                raise
            except Exception as error:
                print(f"Teams: chat selection unavailable ({error}).", flush=True)
        self.wait(dwell)

    def browser(self):
        window = self.open_window(
            "Browser", BROWSERS, "ApneAap Browser Demo",
            lambda: webbrowser.open((PROJECT / "browser_demo.html").as_uri(), new=2),
        )
        if window is None:
            return
        for key in ("{PGDN}", "{PGDN}", "{PGUP}"):
            if not self.keys(window, key):
                return
            self.wait(3)

    def vscode(self):
        path = PROJECT / "app_cycle.py"
        window = self.open_window("VS Code", EDITORS, path.name,
                                  lambda: open_code(path))
        if window is None:
            return
        for line in (25, 65, 110):
            if not self.keys(window, f"^g{line}{{ENTER}}"):
                return
            self.wait(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=int, default=5, choices=range(1, 61),
                        metavar="1-60")
    parser.add_argument("--teams-seconds", type=int, default=120,
                        choices=range(1, 601), metavar="1-600")
    parser.add_argument("--teams-chat", help="Exact visible name of a Teams chat")
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.exit(1, "ApneAap requires Windows 10 or 11.\n")
    try:
        import psutil
        from pywinauto import Desktop, keyboard
    except ImportError as error:
        parser.exit(1, f"{error}. Run py -3 -m pip install -r requirements.txt\n")

    run = Run(args.minutes, Desktop, keyboard, psutil)
    # Ctrl+Alt+F12, with key-repeat disabled.
    if not run.user32.RegisterHotKey(None, HOTKEY_ID, 0x4003, 0x7B):
        parser.exit(1, "Could not register Ctrl+Alt+F12. Close other ApneAap runs.\n")
    print("ApneAap started. Press Ctrl+Alt+F12 in any window to stop.", flush=True)
    try:
        while True:
            for action in (lambda: run.teams(args.teams_chat, args.teams_seconds),
                           run.browser, run.vscode, run.browser):
                run.check()
                try:
                    action()
                except StopCycle:
                    raise
                except Exception as error:
                    print(f"Step skipped ({error}).", flush=True)
                run.wait(1)
    except (StopCycle, KeyboardInterrupt):
        print("ApneAap stopped.", flush=True)
    finally:
        run.user32.UnregisterHotKey(None, HOTKEY_ID)


if __name__ == "__main__":
    main()
