import bleach
from flask import make_response
from database import get_db

def export_user_notes(user_id):
    con = get_db()
    notes = con.execute(
        "SELECT title,content,updated_at FROM notes WHERE user_id=? AND deleted=0 ORDER BY updated_at DESC",
        (user_id,)
    ).fetchall()
    con.close()
    parts = ["<!doctype html><html><head><meta charset='utf-8'><title>Notes export</title></head><body><h1>My Notes</h1>"]
    for note in notes:
        title = bleach.clean(note["title"])
        parts.append(f"<article><h2>{title}</h2>{note['content']}<small>{note['updated_at']}</small></article><hr>")
    parts.append("</body></html>")
    response = make_response("\n".join(parts))
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=my-notes.html"
    return response
