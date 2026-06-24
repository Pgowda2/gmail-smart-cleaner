# 📧 Gmail Smart Cleaner

**AI-powered inbox management** — automatically deletes old emails, detects important ones using Claude AI (or keyword fallback), saves them to Google Calendar and Google Tasks, and shows everything on a sleek dark dashboard.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗑️ **Auto-Delete** | Moves emails older than *N* days to Trash (configurable from UI) |
| 🚫 **Spam Purge** | Permanently deletes all SPAM on every run |
| ⭐ **Star Protection** | Starred emails are **never** touched or deleted |
| 🤖 **AI Classification** | Claude AI classifies emails into `meeting`, `event`, or `job` |
| 🔤 **Keyword Fallback** | If no API key, uses built-in keyword matching |
| 📅 **Calendar Events** | Meetings & events auto-create Google Calendar entries |
| ✅ **Task Creation** | Job-related emails auto-create Google Tasks |
| 📊 **Live Dashboard** | Dark-themed UI with stat cards, tasks panel, and saved-email log |

---

## 📁 Project Structure

```
gmail-smart-cleaner/
├── app.py                 # Flask routes and server
├── cleaner.py             # Main logic: orchestrates all steps
├── gmail_client.py        # All Gmail API calls
├── classifier.py          # AI + keyword email classifier
├── calendar_client.py     # Google Calendar API calls
├── tasks_client.py        # Google Tasks API calls
├── auth.py                # Google OAuth2 login and token refresh
├── config.py              # All constants, keywords, settings
├── templates/
│   └── index.html         # Dashboard UI
├── static/
│   ├── style.css          # Dark glassmorphism theme
│   └── app.js             # JS for fetch calls and UI updates
├── requirements.txt
├── .gitignore             # Excludes token.pickle and credentials.json
└── README.md
```

---

## 🚀 Setup

### 1. Enable Google APIs

Go to [Google Cloud Console](https://console.cloud.google.com/):

1. Create a new project (or select existing)
2. Enable these APIs:
   - **Gmail API**
   - **Google Calendar API**
   - **Google Tasks API**
3. Go to **APIs & Services → Credentials**
4. Create an **OAuth 2.0 Client ID** (Desktop App)
5. Download the JSON and save it as `credentials.json` in the project root

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Claude API Key (Optional)

```bash
# macOS / Linux
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

> If not set, the app uses keyword matching — it still works, just without AI.

### 4. Run the App

```bash
python app.py
```

Open **http://localhost:5000** in your browser. On first run, a browser window will open asking you to authorize Gmail access.

---

## 🧠 How Classification Works

```
┌─────────────────────────────┐
│  Email (subject + body)     │
└────────────┬────────────────┘
             │
     ┌───────▼────────┐
     │ Keyword Match?  │
     └───┬────────┬────┘
        YES       NO
         │         │
         │   ┌─────▼──────────┐
         │   │ Claude API key? │
         │   └──┬─────────┬───┘
         │     YES        NO
         │      │          │
         │  ┌───▼───┐      │
         │  │ Claude │      │
         │  │ Classify│     │
         │  └───┬───┘      │
         │      │          │
     ┌───▼──────▼──────────▼───┐
     │    Classification Result │
     │  {category, is_important │
     │   should_calendar/task}  │
     └────────────┬────────────┘
                  │
        ┌─────────▼─────────┐
        │  Important?        │
        ├──YES──┐   ├──NO───┤
        │       │   │       │
    Save to   Save  Move to
    Calendar  Task   Trash
```

1. **Subject + body** are combined and lowercased
2. **Keyword lists** for `meeting`, `event`, `job` are checked first (fast path)
3. If no keyword match and `ANTHROPIC_API_KEY` is set, **Claude** classifies with a JSON prompt
4. `meeting` / `event` → Google Calendar event (extracts date/time from body, defaults to tomorrow 9 AM)
5. `job` → Google Task (subject as title, sender + summary as notes)
6. Everything else → moved to Trash

---

## 🔒 Privacy

- `credentials.json` and `token.pickle` are listed in `.gitignore` and **never committed**
- All processing happens locally — emails are not sent to any third party (unless Claude AI is enabled, in which case only subject + first 800 chars are sent to Anthropic's API)
- OAuth tokens are stored locally in `token.pickle`

---

## 👤 Author

**Pavan Gowda B S**
GitHub: [@Pgowda2](https://github.com/Pgowda2)

---

## 📄 License

MIT
