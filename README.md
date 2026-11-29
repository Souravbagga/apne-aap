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
