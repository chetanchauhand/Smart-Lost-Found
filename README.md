# Smart Lost & Found Matcher

Smart Lost & Found Matcher is a web-based application designed to help people report lost and found items and identify possible matches between them.

The application uses a Python-based matching system to compare item names, categories, locations, and descriptions. It calculates a matching percentage and displays possible matches to help users identify items more easily.

## Live Demo

[Open Smart Lost & Found Matcher](https://smart-lost-found-u8w6.onrender.com)

## Features

- Report lost and found items.
- Automatically compare lost and found reports.
- Calculate matching percentages based on item details.
- Search reports using keywords.
- Filter reports by category and item type.
- View dashboard statistics.
- Store report information using SQLite.
- Responsive interface for desktop and mobile devices.
- REST API endpoints for managing reports and statistics.

## Technologies Used

**Frontend**
- HTML5
- CSS3
- JavaScript (Vanilla JS)

**Backend**
- Python
- Flask
- REST API

**Database**
- SQLite

**Deployment**
- GitHub
- Render

## Project Structure

```text
Smart-Lost-Found/
│
├── app.py
├── database.py
├── matcher.py
├── requirements.txt
├── Procfile
├── render.yaml
├── README.md
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── instance/
    └── .gitkeep
```

## How Matching Works

The application compares lost and found reports using four main parameters:

| Parameter | Weight |
|---|---:|
| Item Name | 40% |
| Category | 25% |
| Location | 20% |
| Description | 15% |

The matching system uses text similarity techniques to calculate an overall matching percentage.

Reports with a matching score of 18% or higher are considered possible matches and can be displayed in the results.

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/chetanchauhand/Smart-Lost-Found.git
```

### 2. Navigate to the Project Folder

```bash
cd Smart-Lost-Found
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check application status |
| GET | `/api/reports` | Retrieve reports |
| POST | `/api/reports` | Create a new report |
| GET | `/api/reports/<id>` | Retrieve a specific report |
| GET | `/api/stats` | Retrieve dashboard statistics |

## Database

The application uses SQLite to store lost and found reports.

The database is initialized by the backend when the application starts. Report information is stored locally in the configured SQLite database.

Note: The free Render instance does not provide persistent disk storage by default. Data may not survive restarts or redeployments unless persistent storage is configured.

## Deployment

The project is deployed using Render.

Deployment configuration is provided through:

- `Procfile`
- `render.yaml`
- `requirements.txt`

The application uses Gunicorn to serve the Flask backend in the production environment.

## Future Improvements

- User registration and authentication.
- Image upload for lost and found items.
- More advanced similarity matching.
- Email notifications for potential matches.
- Location-based matching.
- Admin dashboard and report management.

## Author

Developed as a Python Flask web development project.

**GitHub:** [chetanchauhand](https://github.com/chetanchauhand)

**Live Project:** [Smart Lost & Found Matcher](https://smart-lost-found-u8w6.onrender.com)

## License

This project is available for educational and learning purposes.
