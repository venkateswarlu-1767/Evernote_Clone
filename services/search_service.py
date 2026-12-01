from database import get_db

def search_notes(user_id, query):
    con = get_db()
    rows = con.execute(
        """SELECT * FROM notes
           WHERE user_id=? AND deleted=0
           AND (title LIKE ? OR content LIKE ? OR tags LIKE ?)
           ORDER BY updated_at DESC""",
        (user_id, f"%{query}%", f"%{query}%", f"%{query}%")
    ).fetchall()
    con.close()
    return rows
