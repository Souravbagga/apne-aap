import argparse
import random
import sys
import threading
import time
from datetime import datetime

try:
    from pynput import keyboard, mouse
except ImportError:
    sys.exit("pynput is not installed. Run:  pip install pynput")


paused = threading.Event()  # set while paused (toggled by the mouse wheel)


def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def get_screen_size():
    """Return (width, height) of the primary screen in real pixels."""
    if sys.platform == "win32":
        import ctypes

        # Make the process DPI aware so coordinates match real pixels
        # on scaled displays (125%, 150%, ...).
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)



def toggle_pause(reason):
    if paused.is_set():
        paused.clear()
        log(f"RESUMED ({reason})")
    else:
        paused.set()
        log(f"PAUSED ({reason}) - click the mouse wheel to resume")


def wait(seconds):
    """Sleep in small chunks so a pause reacts instantly. True if paused."""
    end = time.monotonic() + seconds
    while not paused.is_set():
        remaining = end - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(remaining, 0.1))
    return True


def wait_while_paused():
    while paused.is_set():
        time.sleep(0.1)


def on_click(x, y, button, pressed):
    if pressed and button == mouse.Button.middle:
        toggle_pause("mouse wheel click")


def on_scroll(x, y, dx, dy):
    if not paused.is_set():
        toggle_pause("mouse wheel scroll")


def glide_to(ctrl, target, duration, screen):
    """Move the cursor to target along a curved, eased path."""
    width, height = screen
    sx, sy = ctrl.position
    tx, ty = target

    # Random control point (kept on screen) gives a natural, curved path.
    cx = min(max((sx + tx) / 2 + random.uniform(-250, 250), 0), width - 1)
    cy = min(max((sy + ty) / 2 + random.uniform(-250, 250), 0), height - 1)

    steps = max(30, int(duration * 100))
    for i in range(1, steps + 1):
        if paused.is_set():
            return
        t = i / steps
        t = t * t * (3 - 2 * t)  # ease-in / ease-out
        x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t**2 * tx
        y = (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t**2 * ty
        ctrl.position = (round(x), round(y))
        time.sleep(duration / steps)


def alt_tab(kb, presses):
    """Hold Alt, tap Tab `presses` times, release Alt (always released)."""
    kb.press(keyboard.Key.alt)
    try:
        time.sleep(0.05)
        for _ in range(presses):
            if paused.is_set():
                break
            kb.press(keyboard.Key.tab)
            kb.release(keyboard.Key.tab)
            time.sleep(random.uniform(0.12, 0.3))
    finally:
        kb.release(keyboard.Key.alt)


def parse_args():
    p = argparse.ArgumentParser(
        description="Move the mouse and Alt+Tab at random intervals. "
        "Scroll or click the mouse wheel to pause, click it again to resume, "
        "Ctrl+C to quit."
    )
    p.add_argument("--min-delay", type=float, default=3, help="min seconds between actions (default 3)")
    p.add_argument("--max-delay", type=float, default=10, help="max seconds between actions (default 10)")
    p.add_argument("--min-tabs", type=int, default=1, help="min Tab presses (default 1)")
    p.add_argument("--max-tabs", type=int, default=5, help="max Tab presses (default 5)")
    p.add_argument("--no-alt-tab", action="store_true", help="only move the mouse, skip Alt+Tab")
    p.add_argument("--start-delay", type=float, default=3, help="seconds to wait before starting (default 3)")
    p.add_argument("--margin", type=int, default=60, help="keep cursor this many px away from screen edges (default 60)")
    args = p.parse_args()

    if not 0 < args.min_delay <= args.max_delay:
        p.error("need 0 < --min-delay <= --max-delay")
    if not 1 <= args.min_tabs <= args.max_tabs:
        p.error("need 1 <= --min-tabs <= --max-tabs")
    return args


def main():
    args = parse_args()
    screen = get_screen_size()
    width, height = screen
    margin = min(args.margin, width // 4, height // 4)

    mouse_ctrl = mouse.Controller()
    kb = keyboard.Controller()
    listener = mouse.Listener(on_click=on_click, on_scroll=on_scroll)
    listener.start()

    print("=" * 56)
    print(" Mouse mover + Alt+Tab")
    print(f" Screen      : {width} x {height}")
    print(f" Interval    : {args.min_delay:g}-{args.max_delay:g} s (random)")
    if args.no_alt_tab:
        print(" Alt+Tab     : off")
    else:
        print(f" Alt+Tab     : Tab x {args.min_tabs}-{args.max_tabs} (random)")
    print(" PAUSE       : scroll or click the mouse wheel")
    print(" RESUME      : click the mouse wheel")
    print(" QUIT        : Ctrl+C in this console")
    print("=" * 56, flush=True)

    cycles = 0
    try:
        log(f"Starting in {args.start_delay:g}s...")
        wait(args.start_delay)
        while True:
            wait_while_paused()

            delay = random.uniform(args.min_delay, args.max_delay)
            log(f"Next action in {delay:.1f}s")
            if wait(delay):
                continue

            target = (
                random.randint(margin, width - margin),
                random.randint(margin, height - margin),
            )
            glide_to(mouse_ctrl, target, random.uniform(0.4, 1.2), screen)
            if paused.is_set():
                continue

            cycles += 1
            if args.no_alt_tab:
                log(f"#{cycles} moved mouse to {target}")
                continue

            if wait(random.uniform(0.2, 0.6)):
                continue
            tabs = random.randint(args.min_tabs, args.max_tabs)
            alt_tab(kb, tabs)
            log(f"#{cycles} moved mouse to {target}, Alt+Tab x{tabs}")
    except KeyboardInterrupt:
        pass
    finally:
        kb.release(keyboard.Key.alt)  # never leave Alt stuck down
        listener.stop()

    log(f"Stopped by Ctrl+C after {cycles} action(s). Bye!")


if __name__ == "__main__":
    main()
