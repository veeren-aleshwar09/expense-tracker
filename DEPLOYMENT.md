# Deploying the Expense Tracker

## Fastest Render Setup

1. Push this project to GitHub.
2. Go to https://dashboard.render.com and create a new Web Service.
3. Connect the GitHub repository.
4. Use these settings:
   - Language: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Deploy and open the generated `onrender.com` URL.

## Notes for the Interview

- This app uses FastAPI, Jinja2 templates, SQLAlchemy, SQLite, and bcrypt password hashing.
- On Render's free/basic web service filesystem, the SQLite database is fine for a demo, but data can be temporary across redeploys or service restarts.
- For a production version, move the database to Postgres and store authentication in secure sessions.

## Local Run

On Windows:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/login
```
