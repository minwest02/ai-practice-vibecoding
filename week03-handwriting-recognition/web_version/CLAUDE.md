# web_version — rules for the web app

Inherits all rules from `../CLAUDE.md`. Rules below apply only to this folder.

## Overview
- `app.py`: Flask server. `GET /` serves the page, `POST /predict` receives `{ "image": "<PNG data URL>" }`
  and returns `{ "digit", "confidence", "probabilities" }`.
- `templates/index.html`: drawing canvas (mouse + touch via Pointer Events) and a probability bar chart.

## Rules
- Run on localhost only (`127.0.0.1:5000`); the port can be changed with the `PORT` environment variable.
- Validate input on the server: return HTTP 400 with an `error` message for missing, invalid or empty images.
- Treat transparent pixels as white before prediction.
- No external CDN or JavaScript libraries — plain HTML/CSS/JS.
