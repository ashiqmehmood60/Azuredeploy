# ClearLedger — Personal Expense Tracker

A simple Flask + SQLite expense tracker with three interfaces:
1. Dashboard
2. Add / Edit Expense
3. Expense History & Reports

## Run locally in VS Code

1. Extract this ZIP file.
2. Open the `clearledger_expense_tracker` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment (optional but recommended).

### Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

5. Open the local address shown in the terminal, usually http://127.0.0.1:5000

The SQLite database (`expenses.db`) is created automatically when you run the app. It stores expenses locally in this project folder.

## Azure deployment note

This project is a Flask application. For Azure App Service, use a Python runtime and configure the startup command if needed:

```bash
gunicorn --bind=0.0.0.0 --timeout 600 app:app
```

Add `gunicorn` to `requirements.txt` before using that startup command. For production, set a secure `SECRET_KEY` environment variable and use persistent storage for the database; the local SQLite file may not be durable across some App Service deployment/restart configurations.
