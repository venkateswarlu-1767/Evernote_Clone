from datetime import datetime
from database import get_db

def timestamp():
    return datetime.now().isoformat(timespec="seconds")

def list_notes(user_id, view="all", query="", notebook_id=None):
    con = get_db()
    sql = "SELECT * FROM notes WHERE user_id=?"
    params = [user_id]
    if view == "trash":
        sql += " AND deleted=1"
    elif view == "archive":
        sql += " AND deleted=0 AND archived=1"
    elif view == "favorites":
        sql += " AND deleted=0 AND archived=0 AND favorite=1"
    elif view == "pinned":
        sql += " AND deleted=0 AND archived=0 AND pinned=1"
    else:
        sql += " AND deleted=0 AND archived=0"
    if notebook_id:
        sql += " AND notebook_id=?"
        params.append(notebook_id)
    if query:
        sql += " AND (title LIKE ? OR content LIKE ? OR tags LIKE ?)"
        params.extend([f"%{query}%"] * 3)
    sql += " ORDER BY pinned DESC, updated_at DESC"
    rows = con.execute(sql, params).fetchall()
    con.close()
    return rows

def get_note(note_id, user_id):
    con = get_db()
    row = con.execute(
        "SELECT * FROM notes WHERE id=? AND user_id=?",
        (note_id, user_id)
    ).fetchone()
    con.close()
    return row

def create_note(user_id, notebook_id=None, title="Untitled", content=""):
    con = get_db()
    cur = con.execute(
        """INSERT INTO notes(user_id,notebook_id,title,content,created_at,updated_at)
           VALUES(?,?,?,?,?,?)""",
        (user_id, notebook_id, title, content, timestamp(), timestamp())
    )
    note_id = cur.lastrowid
    con.commit()
    con.close()
    return note_id

def save_note(note_id, user_id, title, content, tags, notebook_id):
    con = get_db()
    old = con.execute(
        "SELECT title,content FROM notes WHERE id=? AND user_id=?",
        (note_id, user_id)
    ).fetchone()
    if not old:
        con.close()
        return False
    if old["title"] != title or old["content"] != content:
        con.execute(
            "INSERT INTO versions(note_id,user_id,title,content,saved_at) VALUES(?,?,?,?,?)",
            (note_id, user_id, old["title"], old["content"], timestamp())
        )
    con.execute(
        """UPDATE notes SET title=?,content=?,tags=?,notebook_id=?,updated_at=?
           WHERE id=? AND user_id=?""",
        (title, content, tags, notebook_id, timestamp(), note_id, user_id)
    )
    con.commit()
    con.close()
    return True
