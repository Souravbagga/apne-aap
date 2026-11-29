# ApneAap

*Ek baar chalao, phir apne aap.*

ApneAap cycles through Teams, a local page in your default browser, and a
project file in VS Code on Windows 10 or 11.

## Run on Windows

Install Python 3.10 or later. Extract the latest ZIP together into one folder,
open the folder in VS Code, and run these commands from its terminal:

```powershell
py -3 -m pip install -r requirements.txt
py -3 apne_aap.py --minutes 3 --teams-seconds 20
```

The cycle starts immediately. It brings Teams forward, waits 20 seconds,
scrolls the browser sample, jumps to a few lines in `app_cycle.py` in VS Code,
and goes back to the browser. It repeats until the timer expires. Press
**Ctrl+Alt+F12** from any app to stop. Keep Windows unlocked.

- **Teams:** ApneAap uses an existing desktop window or opens Teams from the
  Start menu. If Teams is unavailable there, it opens Teams on the web in a separate Chrome or Edge window when available. You may
  need to sign in manually. Leave the Teams tab selected so its window can be
  found when the cycle comes back to it.
- **Browser:** The cycle looks for the local demo tab in Chrome, Edge, Firefox,
  Brave, Opera, Vivaldi, or Arc. If you switch away from that tab, ApneAap may
  reopen the demo page.
- **VS Code:** The cycle opens the file through the installed VS Code executable.
  If VS Code is installed in a custom location, open `app_cycle.py` in VS Code
  first or add the folder containing `Code.exe` to PATH.

Omit `--teams-seconds` to use the default 120-second Teams wait. For optional
chat selection, add `--teams-chat "Exact Chat Name"` and keep the chat list
visible. Teams must expose a unique selectable chat with that name. Opening a
chat may mark its unread messages as read.

The original practice window is available with `py -3 apne_aap.py --practice`.
The `py -3 app_cycle.py` command also runs the app cycle.
