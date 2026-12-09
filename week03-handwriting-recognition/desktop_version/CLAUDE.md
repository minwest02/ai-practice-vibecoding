# desktop_version — rules for the desktop app

Inherits all rules from `../CLAUDE.md`. Rules below apply only to this folder.

## Overview
- `digit_recognition.py`: tkinter window with a 280x280 drawing canvas, [Clear] and [Recognize] buttons.
- `run_digit_recognition.bat`: lets users start the app by double-clicking it in Windows Explorer.

## Rules
- Keep the app runnable without Claude Code: the .bat file installs requirements and starts the app.
- Mirror every canvas stroke onto an off-screen PIL image; predict from that image, never from a screenshot.
- Keyboard shortcuts: Enter = Recognize, Esc = Clear.
- Show the top-3 probabilities under the result so users can see how sure the model is.
