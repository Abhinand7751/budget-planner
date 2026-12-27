# Monthly budget planner
Frontend: HTML/JS (docs/index.html). Backend: Flask (app.py). Database: SQLite (budget.db, created on first run).

**Try it online:** https://abhinand7751.github.io/budget-planner/
(the online version saves data only in your own browser)

## Run in VS Code
1. Install Python 3 and the VS Code "Python" extension.
2. Download or clone this repository, then File > Open Folder > budget-planner.
3. Open Terminal > New Terminal and run:

   Windows:
       py -m venv .venv
       .venv\Scripts\python -m pip install -r requirements.txt
       .venv\Scripts\python app.py

   macOS / Linux:
       python3 -m venv .venv
       .venv/bin/python -m pip install -r requirements.txt
       .venv/bin/python app.py

4. Open http://127.0.0.1:5000 in your browser. Press Ctrl+C to stop.

To back up your data, copy budget.db. There is no login, so keep this on your own computer.
