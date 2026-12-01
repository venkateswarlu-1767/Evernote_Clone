# Evernote Clone

## Run
1. Open this folder in VS Code.
2. Create a virtual environment: `python -m venv .venv`
3. Activate it in PowerShell: `.venv\\Scripts\\Activate.ps1`
4. Install dependencies: `python -m pip install -r requirements.txt`
5. Start the app: `python app.py`
6. Open http://127.0.0.1:5000

The SQLite database is created automatically.

## Features
Login/register, notes, rich-text toolbar, autosave, notebooks, tags, search, favorites, pinning, archive, trash, tasks, reminders, calendar reminder list, templates, attachments, public read-only share links, version snapshots, profile, dark mode and HTML export.

## Notes
- AI service is a placeholder extractive summary, not a connected AI model.
- Share links are public read-only links. Anyone with the URL can view.
- Reminders are stored and displayed; no push/email notifications are sent.
- The calendar is a reminder-date summary, not a full month-grid calendar.
- Add CSRF protection, rate limiting, secure production secrets, HTTPS and deployment hardening before publishing.
