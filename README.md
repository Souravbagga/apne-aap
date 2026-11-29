# ApneAap

*Ek baar chalao, phir apne aap.*

ApneAap is a Windows desktop automation demo. It can open Microsoft Teams, the default browser, and the project README in VS Code, then move the real cursor and simulate selections and scrolling in its own practice list.

## Run on Windows

Install Python 3.10 or later from [python.org](https://www.python.org/downloads/windows/) with Tcl/Tk enabled. Extract the project together into one directory. No third-party Python packages are required.

```powershell
py -3 apne_aap.py
```

1. Set a duration between 1 and 60 minutes and click **Start**.
2. To watch the desktop scenario, bring ApneAap back to the foreground after the apps open. Mouse actions run at random intervals of 1.5 to 5 seconds. Selections and scrolling are applied directly to the practice list.
3. For the browser scenario, click **Run browser demo** on the local sample page. It scrolls to the sample section and selects a sample item.
4. Use **Pause** to suspend mouse actions or **Stop** to end the run. **Esc** also stops the run while ApneAap has focus. The duration continues to elapse while paused or while another app is in front.

Teams and VS Code require their Windows URL handlers. If a launch fails, the activity log shows the error and the demo continues. Clear the launch checkbox to run only the practice window.

## Cycle through the real app windows

Open this folder in VS Code. In its PowerShell terminal, run:

```powershell
py -3 -m pip install -r requirements.txt
py -3 app_cycle.py --minutes 5 --teams-seconds 20
```

The cycle brings Teams to the foreground, waits, scrolls the local sample page
in your default browser, navigates to lines in `apne_aap.py` in VS Code, and
returns to the browser. It repeats until the run expires. Omit
`--teams-seconds` to use the default 120-second Teams stop. Use **Ctrl+Alt+F12**
from any foreground app to stop. Keep Windows unlocked and launch Teams and
VS Code normally under the same Windows account as the script.

To try selecting a specific Teams chat, keep the Teams chat list visible and
pass its exact display name:

```powershell
py -3 app_cycle.py --teams-chat "Demo Chat" --teams-seconds 30
```

Chat selection depends on Teams exposing the conversation as a uniquely named,
selectable accessibility item. Check the terminal for a skip message if your
Teams build exposes the chat differently. Teams selection opens the chat,
which may mark unread messages as read.

Use Chrome, Edge, Firefox, Brave, Opera, Vivaldi, or Arc as the default browser.
The cycle matches the local browser demo by its window title. If you switch
to another tab, the next browser step may reopen the sample page. The original
`apne_aap.py` command still starts the standalone practice window.
