import os, secrets, sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import bleach
from config import Config
from database import get_db, init_db
from services.note_service import list_notes, get_note, create_note, save_note, timestamp
from services.search_service import search_notes
from services.reminder_service import get_reminders
from services.export_service import export_user_notes
from services.ai_service import summarize_text

app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
ALLOWED_EXTENSIONS = {"png","jpg","jpeg","gif","webp","pdf","txt","doc","docx","xls","xlsx","ppt","pptx","csv"}
SAFE_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {"p","br","h1","h2","h3","blockquote","ul","ol","li","pre","code","table","thead","tbody","tr","th","td","img","hr","div","span"}
SAFE_ATTRS = {"a":["href","title","target","rel"],"img":["src","alt","width"],"td":["colspan","rowspan"],"th":["colspan","rowspan"],"span":["style"],"p":["style"]}

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def log_action(action, detail=""):
    con=get_db()
    con.execute("INSERT INTO activity(user_id,action,detail,created_at) VALUES(?,?,?,?)",
                (session["user_id"],action,detail,timestamp()))
    con.commit(); con.close()

def require_note(note_id, allow_deleted=True):
    note=get_note(note_id,session["user_id"])
    if not note or (not allow_deleted and note["deleted"]):
        abort(404)
    return note

@app.context_processor
def globals_for_templates():
    return {"current_user":session.get("user_name"),"current_theme":session.get("theme","light")}

@app.route("/")
def index():
    return redirect(url_for("dashboard" if session.get("user_id") else "login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        mobile = request.form.get("mobile", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not mobile or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))
        if not email.endswith("@gmail.com"):
            flash("Please enter a valid Gmail address.", "error")
            return redirect(url_for("register"))
        if len(mobile) != 10 or not mobile.isdigit():
            flash("Enter a valid 10-digit mobile number.", "error")
            return redirect(url_for("register"))
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))
        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        con = get_db()
        try:
            existing = con.execute(
                "SELECT id FROM users WHERE LOWER(name)=LOWER(?) OR LOWER(email)=LOWER(?)",
                (name, email)
            ).fetchone()
            if existing:
                flash("Username or Gmail already exists.", "error")
                return redirect(url_for("register"))

            cur = con.execute(
                "INSERT INTO users(name,email,mobile,password,created_at) VALUES(?,?,?,?,?)",
                (name, email, mobile, generate_password_hash(password), timestamp())
            )
            con.execute(
                "INSERT INTO notebooks(user_id,name,created_at) VALUES(?,?,?)",
                (cur.lastrowid, "My Notebook", timestamp())
            )
            con.commit()
            flash("Account created successfully. Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            con.rollback()
            flash("That username or Gmail is already registered.", "error")
        except Exception:
            con.rollback()
            app.logger.exception("Registration failed")
            flash("Registration failed. Check the VS Code terminal for details.", "error")
        finally:
            con.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_input = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not login_input or not password:
            flash("Enter your username/Gmail and password.", "error")
            return redirect(url_for("login"))

        con = get_db()
        try:
            user = con.execute(
                "SELECT * FROM users WHERE LOWER(name)=LOWER(?) OR LOWER(email)=LOWER(?)",
                (login_input, login_input.lower())
            ).fetchone()
            if user and check_password_hash(user["password"], password):
                session.clear()
                session.update(
                    user_id=user["id"],
                    user_name=user["name"],
                    theme=user["theme"] or "light"
                )
                flash("Login successful!", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid username/Gmail or password.", "error")
        except Exception:
            app.logger.exception("Login failed")
            flash("Login failed. Check the VS Code terminal for details.", "error")
        finally:
            con.close()

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    view=request.args.get("view","all")
    q=request.args.get("q","").strip()
    notebook_id=request.args.get("notebook",type=int)
    notes=search_notes(session["user_id"],q) if q else list_notes(session["user_id"],view,q,notebook_id)
    con=get_db()
    notebooks=con.execute("SELECT * FROM notebooks WHERE user_id=? ORDER BY name",(session["user_id"],)).fetchall()
    stats={
      "notes":con.execute("SELECT COUNT(*) FROM notes WHERE user_id=? AND deleted=0 AND archived=0",(session["user_id"],)).fetchone()[0],
      "tasks":con.execute("SELECT COUNT(*) FROM tasks WHERE user_id=? AND completed=0",(session["user_id"],)).fetchone()[0],
      "reminders":con.execute("SELECT COUNT(*) FROM notes WHERE user_id=? AND reminder_at IS NOT NULL AND reminder_at!='' AND deleted=0",(session["user_id"],)).fetchone()[0]
    }
    con.close()
    return render_template("dashboard.html",notes=notes,notebooks=notebooks,view=view,q=q,stats=stats)

@app.route("/note/new")
@login_required
def new_note():
    con=get_db()
    book=con.execute("SELECT id FROM notebooks WHERE user_id=? ORDER BY id LIMIT 1",(session["user_id"],)).fetchone()
    con.close()
    note_id=create_note(session["user_id"],book["id"] if book else None)
    log_action("Created note",f"Note #{note_id}")
    return redirect(url_for("editor",note_id=note_id))

@app.route("/note/<int:note_id>",methods=["GET","POST"])
@login_required
def editor(note_id):
    note=require_note(note_id,False)
    con=get_db()
    if request.method=="POST":
        title=request.form.get("title","").strip() or "Untitled"
        body=bleach.clean(request.form.get("content",""),tags=SAFE_TAGS,attributes=SAFE_ATTRS,protocols=["http","https","mailto"],strip=True)
        tags=request.form.get("tags","").strip()
        book_id=request.form.get("notebook_id",type=int)
        valid=con.execute("SELECT id FROM notebooks WHERE id=? AND user_id=?",(book_id,session["user_id"])).fetchone()
        if not valid: book_id=note["notebook_id"]
        save_note(note_id,session["user_id"],title,body,tags,book_id)
        con.close()
        log_action("Updated note",title)
        flash("Note saved.","success")
        return redirect(url_for("editor",note_id=note_id))
    books=con.execute("SELECT * FROM notebooks WHERE user_id=? ORDER BY name",(session["user_id"],)).fetchall()
    attachments=con.execute("SELECT * FROM attachments WHERE note_id=? AND user_id=?",(note_id,session["user_id"])).fetchall()
    con.close()
    return render_template("editor.html",note=note,notebooks=books,attachments=attachments)

@app.route("/note/<int:note_id>/autosave",methods=["POST"])
@login_required
def autosave(note_id):
    require_note(note_id,False)
    data=request.get_json(silent=True) or {}
    title=(data.get("title") or "Untitled")[:200]
    body=bleach.clean(data.get("content",""),tags=SAFE_TAGS,attributes=SAFE_ATTRS,protocols=["http","https"],strip=True)
    con=get_db()
    con.execute("UPDATE notes SET title=?,content=?,updated_at=? WHERE id=? AND user_id=?",
                (title,body,timestamp(),note_id,session["user_id"]))
    con.commit(); con.close()
    return {"ok":True}

@app.route("/note/<int:note_id>/action/<action>",methods=["POST"])
@login_required
def note_action(note_id,action):
    require_note(note_id)
    fields={"favorite","pinned","archived"}
    if action not in fields: abort(400)
    con=get_db()
    con.execute(f"UPDATE notes SET {action}=1-{action},updated_at=? WHERE id=? AND user_id=?",
                (timestamp(),note_id,session["user_id"]))
    con.commit(); con.close()
    return redirect(request.referrer or url_for("dashboard"))

@app.route("/note/<int:note_id>/trash",methods=["POST"])
@login_required
def trash_note(note_id):
    require_note(note_id)
    con=get_db(); con.execute("UPDATE notes SET deleted=1 WHERE id=? AND user_id=?",(note_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("dashboard"))

@app.route("/note/<int:note_id>/restore",methods=["POST"])
@login_required
def restore_note(note_id):
    require_note(note_id)
    con=get_db(); con.execute("UPDATE notes SET deleted=0,archived=0 WHERE id=? AND user_id=?",(note_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("dashboard",view="trash"))

@app.route("/note/<int:note_id>/delete",methods=["POST"])
@login_required
def delete_note(note_id):
    note=require_note(note_id)
    if not note["deleted"]: abort(400)
    con=get_db(); con.execute("DELETE FROM notes WHERE id=? AND user_id=?",(note_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("dashboard",view="trash"))

@app.route("/notebooks",methods=["GET","POST"])
@login_required
def notebooks_page():
    con=get_db()
    if request.method=="POST":
        name=request.form.get("name","").strip()
        if name:
            con.execute("INSERT INTO notebooks(user_id,name,created_at) VALUES(?,?,?)",(session["user_id"],name,timestamp()))
            con.commit()
    books=con.execute("SELECT b.*,(SELECT COUNT(*) FROM notes n WHERE n.notebook_id=b.id AND n.deleted=0) total FROM notebooks b WHERE b.user_id=?",(session["user_id"],)).fetchall()
    con.close()
    return render_template("notebooks.html",notebooks=books)

@app.route("/notebook/<int:book_id>/rename",methods=["POST"])
@login_required
def rename_notebook(book_id):
    con=get_db(); con.execute("UPDATE notebooks SET name=? WHERE id=? AND user_id=?",(request.form.get("name","").strip(),book_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("notebooks_page"))

@app.route("/tags")
@login_required
def tags_page():
    con=get_db(); rows=con.execute("SELECT tags FROM notes WHERE user_id=? AND deleted=0",(session["user_id"],)).fetchall(); con.close()
    tags=sorted({tag.strip() for row in rows for tag in (row["tags"] or "").split(",") if tag.strip()})
    return render_template("tags.html",tags=tags)

@app.route("/tasks",methods=["GET","POST"])
@login_required
def tasks():
    con=get_db()
    if request.method=="POST":
        title=request.form.get("title","").strip()
        if title:
            con.execute("INSERT INTO tasks(user_id,title,due_date,created_at) VALUES(?,?,?,?)",
                        (session["user_id"],title,request.form.get("due_date") or None,timestamp()))
            con.commit()
    items=con.execute("SELECT * FROM tasks WHERE user_id=? ORDER BY completed,due_date",(session["user_id"],)).fetchall()
    con.close()
    return render_template("tasks.html",tasks=items)

@app.route("/task/<int:task_id>/toggle",methods=["POST"])
@login_required
def toggle_task(task_id):
    con=get_db(); con.execute("UPDATE tasks SET completed=1-completed WHERE id=? AND user_id=?",(task_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("tasks"))

@app.route("/task/<int:task_id>/delete",methods=["POST"])
@login_required
def remove_task(task_id):
    con=get_db(); con.execute("DELETE FROM tasks WHERE id=? AND user_id=?",(task_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("tasks"))

@app.route("/reminders")
@login_required
def reminders():
    return render_template("reminders.html",reminders=get_reminders(session["user_id"]))

@app.route("/note/<int:note_id>/reminder",methods=["POST"])
@login_required
def set_reminder(note_id):
    require_note(note_id,False)
    con=get_db(); con.execute("UPDATE notes SET reminder_at=? WHERE id=? AND user_id=?",
        (request.form.get("reminder_at") or None,note_id,session["user_id"])); con.commit(); con.close()
    return redirect(url_for("editor",note_id=note_id))

@app.route("/calendar")
@login_required
def calendar():
    return render_template("calendar.html",reminders=get_reminders(session["user_id"]))

@app.route("/favorites")
@login_required
def favorites():
    return redirect(url_for("dashboard",view="favorites"))

@app.route("/shared")
@login_required
def shared():
    con=get_db(); rows=con.execute("SELECT * FROM notes WHERE user_id=? AND share_token IS NOT NULL",(session["user_id"],)).fetchall(); con.close()
    return render_template("shared.html",notes=rows)

@app.route("/note/<int:note_id>/share",methods=["POST"])
@login_required
def share_note(note_id):
    require_note(note_id,False)
    token=secrets.token_urlsafe(24)
    con=get_db(); con.execute("UPDATE notes SET share_token=? WHERE id=? AND user_id=?",(token,note_id,session["user_id"])); con.commit(); con.close()
    flash("Read-only share link created.","success")
    return redirect(url_for("editor",note_id=note_id))

@app.route("/public/<token>")
def public_note(token):
    con=get_db(); note=con.execute("SELECT title,content,updated_at FROM notes WHERE share_token=? AND deleted=0",(token,)).fetchone(); con.close()
    if not note: abort(404)
    return render_template("shared.html",public_note=note,notes=[])

@app.route("/templates")
@login_required
def templates_page():
    templates=[
      ("Meeting Notes","<h2>Meeting</h2><p>Date:</p><h3>Attendees</h3><ul><li></li></ul><h3>Agenda</h3><p></p><h3>Action items</h3><ul><li></li></ul>"),
      ("Study Notes","<h2>Topic</h2><h3>Key concepts</h3><ul><li></li></ul><h3>Questions</h3><p></p><h3>Summary</h3><p></p>"),
      ("Daily Journal","<h2>Today</h2><h3>What happened?</h3><p></p><h3>What I learned</h3><p></p>"),
      ("Project Plan","<h2>Project</h2><h3>Goal</h3><p></p><h3>Milestones</h3><ul><li></li></ul>")
    ]
    return render_template("templates.html",templates=templates)

@app.route("/template/create",methods=["POST"])
@login_required
def create_from_template():
    con=get_db(); book=con.execute("SELECT id FROM notebooks WHERE user_id=? LIMIT 1",(session["user_id"],)).fetchone(); con.close()
    nid=create_note(session["user_id"],book["id"] if book else None,request.form.get("title","New note"),request.form.get("content",""))
    return redirect(url_for("editor",note_id=nid))

@app.route("/attachments")
@login_required
def attachments():
    con=get_db(); rows=con.execute("SELECT a.*,n.title FROM attachments a JOIN notes n ON n.id=a.note_id WHERE a.user_id=? ORDER BY a.created_at DESC",(session["user_id"],)).fetchall(); con.close()
    return render_template("attachments.html",attachments=rows)

@app.route("/note/<int:note_id>/upload",methods=["POST"])
@login_required
def upload(note_id):
    require_note(note_id,False)
    f=request.files.get("file")
    if not f or not f.filename: return redirect(url_for("editor",note_id=note_id))
    filename=secure_filename(f.filename)
    ext=filename.rsplit(".",1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        flash("File type not allowed.","error"); return redirect(url_for("editor",note_id=note_id))
    stored=secrets.token_hex(12)+"_"+filename
    f.save(os.path.join(app.config["UPLOAD_FOLDER"],stored))
    con=get_db(); con.execute("INSERT INTO attachments(note_id,user_id,filename,stored_name,created_at) VALUES(?,?,?,?,?)",
        (note_id,session["user_id"],filename,stored,timestamp())); con.commit(); con.close()
    return redirect(url_for("editor",note_id=note_id))

@app.route("/attachment/<int:attachment_id>")
@login_required
def download(attachment_id):
    con=get_db(); row=con.execute("SELECT * FROM attachments WHERE id=? AND user_id=?",(attachment_id,session["user_id"])).fetchone(); con.close()
    if not row: abort(404)
    return send_from_directory(app.config["UPLOAD_FOLDER"],row["stored_name"],as_attachment=True,download_name=row["filename"])

@app.route("/activity")
@login_required
def activity():
    con=get_db(); rows=con.execute("SELECT * FROM activity WHERE user_id=? ORDER BY created_at DESC LIMIT 100",(session["user_id"],)).fetchall(); con.close()
    return render_template("activity.html",activities=rows)

@app.route("/profile",methods=["GET","POST"])
@login_required
def profile():
    con=get_db()
    if request.method=="POST":
        name=request.form.get("name","").strip()
        if name:
            con.execute("UPDATE users SET name=? WHERE id=?",(name,session["user_id"]))
            session["user_name"]=name
            con.commit()
    user=con.execute("SELECT * FROM users WHERE id=?",(session["user_id"],)).fetchone()
    con.close()
    return render_template("profile.html",user=user)

@app.route("/settings",methods=["GET","POST"])
@login_required
def settings():
    if request.method=="POST":
        theme=request.form.get("theme","light")
        if theme not in ("light","dark"): theme="light"
        con=get_db(); con.execute("UPDATE users SET theme=? WHERE id=?",(theme,session["user_id"])); con.commit(); con.close()
        session["theme"]=theme
        flash("Settings saved.","success")
    return render_template("settings.html")

@app.route("/versions/<int:note_id>")
@login_required
def versions(note_id):
    require_note(note_id)
    con=get_db(); rows=con.execute("SELECT * FROM versions WHERE note_id=? AND user_id=? ORDER BY saved_at DESC",(note_id,session["user_id"])).fetchall(); con.close()
    return render_template("activity.html",activities=rows)

@app.route("/version/<int:version_id>/restore",methods=["POST"])
@login_required
def restore_version(version_id):
    con=get_db(); v=con.execute("SELECT * FROM versions WHERE id=? AND user_id=?",(version_id,session["user_id"])).fetchone()
    if not v: con.close(); abort(404)
    con.execute("UPDATE notes SET title=?,content=?,updated_at=? WHERE id=? AND user_id=?",(v["title"],v["content"],timestamp(),v["note_id"],session["user_id"]))
    con.commit(); con.close()
    return redirect(url_for("editor",note_id=v["note_id"]))

@app.route("/ai/summarize",methods=["POST"])
@login_required
def ai_summarize():
    return {"summary":summarize_text(request.json.get("text",""))}

@app.route("/export")
@login_required
def export():
    return export_user_notes(session["user_id"])

@app.errorhandler(404)
def not_found(error):
    return render_template("error.html"),404

if __name__ == "__main__":
    init_db()
    # Add the mobile column to older SQLite databases without deleting existing data.
    con = get_db()
    user_columns = [
        row["column_name"]
        for row in con.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'users'
                """).fetchall()
    ]
    if "mobile" not in user_columns:
        con.execute("ALTER TABLE users ADD COLUMN mobile TEXT")
        con.commit()
    con.close()
    print("Database initialized successfully!")
    app.run(host="127.0.0.1", port=5000, debug=True)
