
import re
import psycopg2
from psycopg2.extras import DictCursor
from config import Config


class CursorResult:
    def __init__(self, cursor, lastrowid=None):
        self._cursor = cursor
        self.lastrowid = lastrowid

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()


class DatabaseConnection:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=None):
        sql = sql.replace("?", "%s")
        cursor = self.connection.cursor(cursor_factory=DictCursor)

        lastrowid = None

        if re.match(r"\s*INSERT\s+INTO\b", sql, re.I) and not re.search(
            r"\bRETURNING\b", sql, re.I
        ):
            sql = sql.rstrip().rstrip(";") + " RETURNING id"
            cursor.execute(sql, params or ())
            inserted = cursor.fetchone()
            if inserted:
                lastrowid = inserted["id"]
        else:
            cursor.execute(sql, params or ())

        return CursorResult(cursor, lastrowid)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


def get_db():
    if not Config.DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing in .env")

    connection = psycopg2.connect(
        Config.DATABASE_URL,
        sslmode="require",
        connect_timeout=15
    )

    return DatabaseConnection(connection)


def init_db():
    con = get_db()

    try:
        statements = [
            """CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                mobile VARCHAR(15),
                password TEXT NOT NULL,
                theme VARCHAR(20) DEFAULT 'light',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",

            "ALTER TABLE users ADD COLUMN IF NOT EXISTS mobile VARCHAR(15)",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS password TEXT",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS theme VARCHAR(20) DEFAULT 'light'",

            """CREATE TABLE IF NOT EXISTS notebooks (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                name VARCHAR(150) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""",

            """CREATE TABLE IF NOT EXISTS notes (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                notebook_id INTEGER REFERENCES notebooks(id) ON DELETE SET NULL,
                title TEXT NOT NULL DEFAULT 'Untitled',
                content TEXT DEFAULT '',
                tags TEXT DEFAULT '',
                favorite INTEGER DEFAULT 0,
                pinned INTEGER DEFAULT 0,
                archived INTEGER DEFAULT 0,
                deleted INTEGER DEFAULT 0,
                reminder_at TEXT,
                share_token TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )""",

            """CREATE TABLE IF NOT EXISTS versions (
                id SERIAL PRIMARY KEY,
                note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL,
                title TEXT,
                content TEXT,
                saved_at TEXT NOT NULL
            )""",

            """CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                due_date TEXT,
                completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )""",

            """CREATE TABLE IF NOT EXISTS attachments (
                id SERIAL PRIMARY KEY,
                note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                filename TEXT NOT NULL,
                stored_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""",

            """CREATE TABLE IF NOT EXISTS activity (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                action TEXT NOT NULL,
                detail TEXT,
                created_at TEXT NOT NULL
            )""",

            "CREATE UNIQUE INDEX IF NOT EXISTS users_email_lower_idx ON users (LOWER(email))"
        ]

        for statement in statements:
            con.execute(statement)

        con.commit()
        print("Supabase database initialized successfully!")

    except Exception:
        con.rollback()
        raise

    finally:
        con.close()
