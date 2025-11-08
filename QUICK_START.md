# Quick Start Guide

## Prerequisites Checklist
- [ ] Python 3.8+ installed
- [ ] PostgreSQL installed and running
- [ ] pip installed

## Installation (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Create PostgreSQL Database
```sql
CREATE DATABASE resume_screener;
```

### 3. Create .env File
Create `.env` file in `backend/` directory:
```
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=resume_screener
```

### 4. Initialize Database
```bash
python setup_database.py
```

### 5. Run Application
```bash
python app.py
```

Server runs on: `http://localhost:5000`

## API Usage

### Upload Job Description
```bash
curl -X POST http://localhost:5000/upload-jd \
  -H "Content-Type: application/json" \
  -d '{"description": "Job description text here..."}'
```

### Upload Resume
```bash
curl -X POST http://localhost:5000/upload-resume \
  -F "resume=@path/to/resume.pdf"
```

### Get Ranked Candidates
```bash
curl http://localhost:5000/get-candidates
```

## Project Structure
```
backend/
├── app.py              # Main Flask application
├── database.py         # Database configuration
├── models.py           # SQLAlchemy models
├── nlp_engine.py       # NLP processing logic
├── requirements.txt    # Dependencies
├── setup_database.py   # Database setup script
├── test_api.py         # API testing script
└── uploads/            # Resume PDF storage
```

## Need Help?
See `README.md` for detailed documentation and `SETUP.md` for troubleshooting.

