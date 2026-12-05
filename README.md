# ApneAap

*Ek baar chalao, phir apne aap.*

Mouse Mover + Alt-Tab
A lightweight Windows Python utility that automatically moves the mouse along smooth, curved paths and optionally switches between open applications using Alt+Tab. Useful for desktop automation demonstrations and UI testing.
Features
- Smooth, randomized mouse movement.
- Random intervals between actions (3–10 seconds by default).
- Optional automatic Alt+Tab switching (1–5 Tab presses by default).
- Pause and resume using the mouse wheel.
- Configurable delays, screen margins and startup delay.
- Timestamped console logs.
- Graceful shutdown with Ctrl+C.
Requirements
- Windows 10 or 11 (the script uses Windows-specific screen APIs).
- Python 3
- pynput library
Installation
1. Download or clone this repository using GitHub's Code menu.
2. Open Command Prompt or PowerShell in the project folder.
3. Install the dependency:
python -m pip install pynput
Usage
Run the script:
python mouse_mover.py
Mouse movement only
python mouse_mover.py --no-alt-tab
Custom movement intervals
python mouse_mover.py --min-delay 10 --max-delay 30 --no-alt-tab
Custom startup delay
python mouse_mover.py --start-delay 10
View all available options
python mouse_mover.py --help
Controls
Action	Control
Pause	Scroll or click the mouse wheel
Resume	Click the mouse wheel
Stop	Focus the terminal and press Ctrl+C


Command-line arguments
Argument	Default	Description
--min-delay	3	Minimum wait between actions, in seconds
--max-delay	10	Maximum wait between actions, in seconds
--min-tabs	1	Minimum number of Tab presses
--max-tabs	5	Maximum number of Tab presses
--no-alt-tab	Off	Disable application switching
--start-delay	3	Startup delay, in seconds
--margin	60	Requested distance from screen edges, in pixels


Delay ranges must satisfy 0 < min-delay <= max-delay, and Tab ranges must satisfy 1 <= min-tabs <= max-tabs.
How it works
The script detects the primary Windows display dimensions, waits for a random interval, then moves the cursor to a randomly selected position using a curved, eased path. Unless disabled, it subsequently performs a randomized Alt+Tab sequence. A mouse listener handles pause and resume controls.
Project structure
.
├── mouse_mover.py
└── README.md
Troubleshooting
If python is not recognized on Windows, try the Python launcher:
py -m pip install pynput
py mouse_mover.py
If the script reports that pynput is missing, install it using the same Python interpreter used to run the script.
Responsible use
Run this utility only on computers where you have permission to automate input. Automatic mouse movements and application switching may interrupt your work. Save important files before starting and follow applicable workplace and device policies. This utility is not a substitute for genuine user activity.
Contributing
Suggestions, bug reports and pull requests are welcome.