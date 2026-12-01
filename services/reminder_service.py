from database import get_db

def get_reminders(user_id):
    con = get_db()
    rows = con.execute(
        """SELECT * FROM notes WHERE user_id=? AND deleted=0
           AND reminder_at IS NOT NULL AND reminder_at!=''
           ORDER BY reminder_at""",
        (user_id,)
    ).fetchall()
    con.close()
    return rows
