# Evernote Clone – Digital Note Management System

A web-based digital note management application inspired by Evernote. This project helps users create, organize, edit, search, and manage their notes in one place. It also includes AI-powered features to improve productivity and make note management easier.

## 🚀 Features

- **User Authentication:** Secure user registration and login.
- **Dashboard:** View and manage notes from a single dashboard.
- **Create Notes:** Create and save digital notes.
- **Edit and Delete Notes:** Update or remove existing notes.
- **Notebooks:** Organize notes into different notebooks.
- **Tags:** Categorize notes using tags.
- **Search:** Quickly find notes.
- **Favorites:** Save important notes for quick access.
- **Tasks:** Manage daily tasks.
- **Calendar:** Organize activities and schedules.
- **Reminders:** Set reminders for important activities.
- **Attachments:** Manage files attached to notes.
- **AI Features:** AI-powered assistance for note management.
- **Export Notes:** Export notes for external use.
- **Dark Mode:** Switch between light and dark themes.
- **User Profile:** Manage personal account information.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Web page structure |
| CSS3 | Styling and design |
| JavaScript | Frontend interactions |
| Supabase | Cloud database |
| SQLite | Local database support |
| Git & GitHub | Version control |
| Render | Cloud deployment |

## 📂 Project Structure

```text
Evernote-Clone/
│
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── README.md
│
├── services/
│   ├── ai_service.py
│   ├── export_service.py
│   ├── note_service.py
│   ├── reminder_service.py
│   └── search_service.py
│
├── database/
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── editor.html
│   ├── notebooks.html
│   ├── tags.html
│   ├── tasks.html
│   ├── calendar.html
│   ├── reminders.html
│   ├── favorites.html
│   ├── attachments.html
│   ├── profile.html
│   └── settings.html
│
└── static/
    ├── css/
    │   ├── style.css
    │   ├── editor.css
    │   └── dark-mode.css
    │
    └── js/
        ├── script.js
        ├── editor.js
        ├── autosave.js
        └── calendar.js
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/venkateswarlu-1767/Evernote_Clone.git
```

### 2. Open the Project Folder

```bash
cd Evernote_Clone
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project folder.

Add your credentials:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SECRET_KEY=your_secret_key
```

Use the exact environment variable names expected by your application.

**Important:** Never upload `.env` or database credentials to GitHub.

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## 🗄️ Database

This project uses Supabase as its cloud database.

Database functionality includes:

- User information management
- Note storage
- Notebook management
- Tags and categories
- Tasks and reminders
- Other application data

## ☁️ Deployment

The application can be deployed using Render.

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
gunicorn app:app
```

Configure the required Supabase credentials and Flask secret key in Render's Environment settings.

## 🔗 GitHub Repository

https://github.com/venkateswarlu-1767/Evernote_Clone

## 🎯 Project Objective

The main objective of this project is to develop a digital note management system that allows users to store, organize, and access their notes efficiently. The application combines web technologies, cloud database services, and AI-powered functionality to improve productivity.

## 🔮 Future Enhancements

- Voice-to-text note creation
- AI-powered note summarization
- Real-time collaboration
- Advanced note sharing
- Mobile-friendly application
- Improved AI search functionality

## 👨‍💻 Developer

**Project Name:** Evernote – Digital Note Management System

**Project Type:** Open Innovation Project

**University:** Sai University

**Technology:** Python, Flask, Supabase, HTML, CSS, JavaScript

---

⭐ If you find this project useful, feel free to explore the repository and contribute.
