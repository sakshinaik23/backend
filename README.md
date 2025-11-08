# Smart Resume Screener - Flask Backend

A Flask-based backend application that uses NLP (Natural Language Processing) to compare resumes with job descriptions and rank candidates based on similarity scores.

## Features

- 📄 Upload Job Description (plain text)
- 📎 Upload multiple resumes (PDF format)
- 🔍 Extract text from PDF resumes
- 🤖 Compare resumes with JD using NLP (cosine similarity)
- 💾 Store results in PostgreSQL database
- 📊 Get ranked candidate list (highest to lowest score)

## Technologies Used

- **Flask** - Web framework
- **Flask-CORS** - Cross-Origin Resource Sharing support
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Database
- **pdfplumber** - PDF text extraction
- **spaCy** - NLP processing
- **scikit-learn** - Cosine similarity calculation
- **psycopg2-binary** - PostgreSQL adapter

## Prerequisites

1. **Python 3.8+** installed on your system
2. **PostgreSQL** installed and running
3. **pip** (Python package manager)

## Installation

### Step 1: Clone/Download the project

Navigate to the backend directory:
```bash
cd backend
```

### Step 2: Create a virtual environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install spaCy language model

```bash
python -m spacy download en_core_web_sm
```

### Step 5: Set up PostgreSQL Database

#### Create Database:

1. Open PostgreSQL command line or pgAdmin
2. Run the following SQL command:

```sql
CREATE DATABASE resume_screener;
```

Alternatively, using command line:
```bash
psql -U postgres
CREATE DATABASE resume_screener;
\q
```

#### Create .env file:

1. Copy the example environment file:
```bash
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac
```

2. Edit `.env` file with your PostgreSQL credentials:
```
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=resume_screener
```

**Note:** Replace `your_password` with your actual PostgreSQL password.

### Step 6: Run the Flask Application

```bash
python app.py
```

The server will start on `http://127.0.0.1:5000`

The application will automatically create the required database tables on first run.

## API Endpoints

### 1. Health Check
- **GET** `/`
- Returns API status

### 2. Upload Job Description
- **POST** `/upload-jd`
- **Body (JSON):**
```json
{
  "description": "Job description text here..."
}
```
- **Response:**
```json
{
  "status": "success",
  "message": "Job description uploaded successfully",
  "data": {
    "id": 1,
    "created_at": "2024-01-01T12:00:00"
  }
}
```

### 3. Upload Resume
- **POST** `/upload-resume`
- **Body (form-data):**
  - Key: `resume`
  - Value: PDF file
- **Response:**
```json
{
  "status": "success",
  "message": "Resume uploaded and processed successfully",
  "data": {
    "id": 1,
    "filename": "resume.pdf",
    "score": 0.85,
    "uploaded_at": "2024-01-01T12:00:00"
  }
}
```

### 4. Get Ranked Candidates
- **GET** `/get-candidates`
- **Response:**
```json
{
  "status": "success",
  "message": "Found 5 candidate(s)",
  "data": [
    {
      "id": 1,
      "filename": "resume1.pdf",
      "score": 0.92,
      "uploaded_at": "2024-01-01T12:00:00"
    },
    {
      "id": 2,
      "filename": "resume2.pdf",
      "score": 0.85,
      "uploaded_at": "2024-01-01T12:05:00"
    }
  ]
}
```

### 5. Get Latest Job Description
- **GET** `/get-latest-jd`
- Returns the most recently uploaded job description

## Project Structure

```
backend/
│
├── app.py                → Main Flask application
├── database.py           → Database setup and configuration
├── models.py             → SQLAlchemy models (JobDescription, Candidate)
├── nlp_engine.py         → NLP logic (PDF parsing + cosine similarity)
├── requirements.txt      → Python dependencies
├── .env.example          → Example environment variables
├── README.md             → This file
└── uploads/              → Folder for uploaded resume PDFs
```

## Database Schema

### Table: `job_descriptions`
- `id` (Integer, Primary Key)
- `description` (Text)
- `created_at` (DateTime)

### Table: `candidates`
- `id` (Integer, Primary Key)
- `filename` (String)
- `resume_text` (Text)
- `score` (Float)
- `uploaded_at` (DateTime)

## How It Works

1. **Upload Job Description**: Store the job description text in the database
2. **Upload Resume**: 
   - Extract text from PDF using pdfplumber
   - Get the latest job description from database
   - Calculate cosine similarity using TF-IDF vectors
   - Store candidate data with similarity score
3. **Get Candidates**: Retrieve all candidates ranked by score (highest first)

## Testing the API

### Using cURL:

**Upload Job Description:**
```bash
curl -X POST http://localhost:5000/upload-jd \
  -H "Content-Type: application/json" \
  -d '{"description": "We are looking for a Python developer with Flask experience..."}'
```

**Upload Resume:**
```bash
curl -X POST http://localhost:5000/upload-resume \
  -F "resume=@/path/to/resume.pdf"
```

**Get Candidates:**
```bash
curl -X GET http://localhost:5000/get-candidates
```

### Using Python requests:

```python
import requests

# Upload JD
response = requests.post('http://localhost:5000/upload-jd', 
    json={'description': 'Job description here...'})
print(response.json())

# Upload Resume
with open('resume.pdf', 'rb') as f:
    response = requests.post('http://localhost:5000/upload-resume',
        files={'resume': f})
print(response.json())

# Get Candidates
response = requests.get('http://localhost:5000/get-candidates')
print(response.json())
```

## Troubleshooting

### Issue: spaCy model not found
**Solution:** Run `python -m spacy download en_core_web_sm`

### Issue: Database connection error
**Solution:** 
- Check if PostgreSQL is running
- Verify database credentials in `.env` file
- Ensure database `resume_screener` exists

### Issue: Cannot extract text from PDF
**Solution:**
- Ensure PDF contains readable text (not scanned images)
- Check if PDF is corrupted
- Verify file is a valid PDF

### Issue: Port 5000 already in use
**Solution:** Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

## Notes

- Maximum file size: 16MB
- Only PDF files are accepted for resumes
- The system uses the latest uploaded job description for comparison
- Scores range from 0.0 to 1.0 (higher is better)
- All timestamps are in UTC

## License

This project is open source and available under the MIT License.

