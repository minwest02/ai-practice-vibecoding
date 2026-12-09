# Study-01 — Handwritten Digit Recognition

Recognizes handwritten digits (0-9) drawn by the user, using a model trained on the MNIST dataset.
This is the project root: rules here apply to both `desktop_version/` and `web_version/`.

## Project Overview
- Desktop app (tkinter) and web app (Flask) share one model module, `digit_model.py`.
- The model is trained once and cached as `model.joblib` (not committed to git).

## Commands
- Install: `pip install -r requirements.txt`
- Desktop: `python desktop_version/digit_recognition.py` or double-click `desktop_version/run_digit_recognition.bat`
- Web: `python web_version/app.py` then open http://localhost:5000
- Retrain from scratch: `python digit_model.py`

## Tech Stack
- Python 3.10+
- scikit-learn (MLPClassifier), NumPy, Pillow, joblib
- Flask (web version only), tkinter (desktop version, bundled with Python on Windows)

## Architecture
- `digit_model.py` — data loading (MNIST via OpenML, offline fallback to sklearn 8x8 digits),
  training, caching, MNIST-style preprocessing (crop → fit 20x20 → center of mass in 28x28), prediction
- `desktop_version/` — tkinter GUI (see its CLAUDE.md)
- `web_version/` — Flask server + HTML canvas page (see its CLAUDE.md)

## Code Style
- Write all code and comments in English.
- Keep folder and file names in English letters and digits only (Korean paths can cause encoding errors).
- Handle an empty canvas gracefully (return None, show a friendly message).

## Project Memory
- 앞으로 만드는 모든 파일은 날짜와 시간을 주석으로 표시해 줘.
  (Every new file starts with a `Created: YYYY-MM-DD HH:MM (KST)` comment.)

## Development Notes
- First run downloads MNIST (~15 MB) and trains for 1-3 minutes; later runs load the cache.
- If the download fails, the app still works with the smaller 8x8 dataset (lower accuracy).
