# Foundry — Smart Lost & Found Matcher

A small, full-stack community lost-and-found board built with HTML, CSS, vanilla JavaScript, Flask and SQLite. It is designed for a college, office, station or other shared public space.

## What it does

- Publish Lost and Found reports with item, category, location, description and contact details.
- Search reports and filter by report type or category.
- Calculate possible matches automatically when a report is submitted.
- Display live dashboard totals and recent reports.
- Store records in SQLite rather than temporary browser storage.
- Start with six fictional demo reports (seeded only when the database is empty).
- Expose JSON REST endpoints for the frontend and API testing.

## Project layout

```text
smart-lost-found/
├── app.py
├── database.py
├── matcher.py
├── requirements.txt
├── Procfile
├── render.yaml
├── README.md
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── instance/
    └── (database is created here on first run)
```

## Requirements

- Python 3.10 or newer (Python 3.12 recommended)
- VS Code
- A modern browser

## Run locally on Windows

Open PowerShell in the project folder:

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The SQLite database is created automatically at `instance/lost_found.db`, with six fictional starter reports on first launch.

Stop the server with `Ctrl + C`.

### Test the backend

In a second PowerShell terminal, from the project folder:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
Invoke-RestMethod http://127.0.0.1:5000/api/stats
Invoke-RestMethod "http://127.0.0.1:5000/api/reports"
```

Create a sample report using PowerShell:

```powershell
$body = @{
  type = "lost"
  item_name = "Blue water bottle"
  category = "Other"
  location = "College library"
  description = "Blue steel bottle with a small mountain sticker"
  reporter_name = "Demo Student"
  contact = "demo@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/reports `
  -ContentType "application/json" -Body $body
```

To inspect a particular report, use `/api/reports/1` (replace `1` with the returned report ID).

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/stats` | Lost, found, matched and total counts |
| GET | `/api/reports` | List reports |
| GET | `/api/reports?q=bottle` | Search report text |
| GET | `/api/reports?type=lost` | Filter by lost/found |
| GET | `/api/reports?category=Keys` | Filter by category |
| POST | `/api/reports` | Create a report |
| GET | `/api/reports/1` | Report details and possible matches |

POST body example:

```json
{
  "type": "found",
  "item_name": "Black wallet",
  "category": "Accessories",
  "location": "Main reception",
  "description": "Slim black wallet with a library card inside",
  "reporter_name": "Aarav",
  "contact": "aarav@example.com"
}
```

All six report fields are required. The API returns HTTP 201 when a report is created and HTTP 400 for invalid input.

## How the matching engine works

The matcher compares a new report with existing reports of the opposite type. It tokenises words, removes common filler words and calculates text similarity for the item name, location and description. Category is an exact-match signal.

The score is a weighted combination:

- Item name similarity: 40%
- Category match: 25%
- Location similarity: 20%
- Description similarity: 15%

The result is shown as a percentage and sorted from highest to lowest. Scores below 18% are hidden to keep weak suggestions off the board. This is a helpful lead score, not proof that two reports describe the same physical item. Users should verify details before arranging a return.

## Sample demo workflow

1. Open the website and note the dashboard totals; six fictional starter reports are already on the board.
2. Click **I found something**.
3. Enter: `Blue water bottle`, category `Other`, location `College library`, description `Blue steel bottle with a small mountain sticker`, reporter `Demo Finder`, and a demo contact.
4. Publish the report.
5. Click **I lost something** and add a similar report, for example `Blue steel bottle`, location `Library`, description `Steel bottle, blue colour, mountain sticker on the side`.
6. Publish it. The matching engine should return a high-scoring possible lead.
7. Search for `bottle`, then try the Lost/Found and category filters.
8. Refresh the browser. Reports remain because they are stored in SQLite.

For a clean presentation, use fictional names and contact details. Do not enter real personal contact information into a publicly deployed demo.

## GitHub

Create an empty repository on GitHub first. Then run these commands in the project folder, replacing the remote URL:

```powershell
git init
git add .
git commit -m "Initial project"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

If Git says `remote origin already exists`, run:

```powershell
git remote set-url origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

## Deploy on Render

1. Push the project to GitHub.
2. In Render, choose **New + → Blueprint** and select the repository. Render reads `render.yaml`.
3. The build command is `pip install -r requirements.txt`.
4. The start command is `gunicorn app:app`.
5. The blueprint provisions a 1 GB persistent disk mounted at `/var/data` and sets `DATABASE_PATH=/var/data/lost_found.db`.
6. Deploy and open the generated `onrender.com` URL. Check `/api/health`.

**Important persistence note:** SQLite data is stored on the mounted disk because `DATABASE_PATH` points inside `/var/data`. The database is persistent across deploys while the disk remains attached. The free web-service tier may not support persistent disks; use a Render plan that supports disks. If you remove the disk or change the path to an ephemeral filesystem, data persistence is not guaranteed. Back up important data.

The app binds to `0.0.0.0` and reads the port from Render's `PORT` environment variable. Gunicorn is used in production; Flask's development server is only for local development.

## Troubleshooting

- **`python` is not recognised:** install Python from python.org and enable the PATH option, then reopen PowerShell.
- **Activation is blocked:** run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again.
- **`No module named flask`:** activate `venv` and run `pip install -r requirements.txt`.
- **Port 5000 is busy:** run `$env:PORT=5001; python app.py`, then open `http://127.0.0.1:5001`.
- **Database permission error:** make sure the project folder is writable. On Render, confirm the disk mount path and `DATABASE_PATH` environment variable match.
- **No match appears:** matching requires a report of the opposite type. Use similar item names, category, location and description to create a strong demo match.
- **Changes do not appear:** hard refresh the browser with `Ctrl + F5`.

## Viva questions and answers

**1. What is HTML?**  
HTML is the markup language used to structure a webpage, such as headings, forms, buttons and report cards.

**2. What is CSS?**  
CSS controls the presentation of the webpage, including layout, colours, spacing, typography and responsive behaviour.

**3. What does JavaScript do here?**  
Vanilla JavaScript handles form submission, API requests, search filters, report rendering and user feedback without a frontend framework.

**4. What is Python?**  
Python is the backend programming language used to validate incoming data, run matching logic and communicate with the database.

**5. What is Flask?**  
Flask is a lightweight Python web framework. It serves the HTML page and provides REST API routes such as `/api/reports` and `/api/stats`.

**6. What is SQLite?**  
SQLite is a lightweight relational database stored in a file. It stores reports in a table and supports SQL queries without a separate database server.

**7. What is a REST API?**  
A REST API exposes application operations through HTTP methods. This project uses GET to read data and POST to create reports, with JSON as the data format.

**8. How does the matching algorithm work?**  
It compares only opposite report types. It combines item-name similarity (40%), category equality (25%), location similarity (20%) and description similarity (15%) into a percentage.

**9. Is a 90% match guaranteed to be the same item?**  
No. It is a ranking score that helps people find promising reports. The item must still be verified by its owner.

**10. Why use SQLite?**  
It is simple to set up for a small project, requires no separate database server and stores data persistently in a database file. For a larger multi-instance service, PostgreSQL is a stronger option.

**11. Why use Gunicorn on Render?**  
Gunicorn is a production WSGI server that runs the Flask application. Flask's built-in server is intended for development.

**12. What is input validation?**  
It checks that required fields are present, values are allowed and text lengths are within limits before saving data.

## Scope and production considerations

This is a functional mini-project suitable for a local demonstration and a small community pilot. A public production service should add authentication, abuse reporting, rate limiting, moderation, contact-detail privacy controls, backups and a safer private messaging flow. The current demo displays the contact field in report details, so use fictional demo details during classroom presentations.
