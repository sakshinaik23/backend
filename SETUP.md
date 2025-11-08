# Quick Setup Guide

## Step-by-Step Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install spaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 3. Create PostgreSQL Database

**Using psql command line:**
```bash
psql -U postgres
CREATE DATABASE resume_screener;
\q
```

**Or using pgAdmin:**
- Open pgAdmin
- Right-click on "Databases" → Create → Database
- Name: `resume_screener`
- Click Save

### 4. Create .env File

Create a file named `.env` in the `backend` directory with the following content:

```
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=resume_screener
```

**Important:** Replace `your_postgres_password` with your actual PostgreSQL password.

### 5. Initialize Database Tables

```bash
python setup_database.py
```

### 6. Run the Application

```bash
python app.py
```

The server will start on `http://127.0.0.1:5000`

## Verification

Test the API using curl:

```bash
# Health check
curl http://localhost:5000/

# Upload job description
curl -X POST http://localhost:5000/upload-jd -H "Content-Type: application/json" -d "{\"description\": \"We need a Python developer\"}"

# Get latest JD
curl http://localhost:5000/get-latest-jd

# Get candidates (after uploading resumes)
curl http://localhost:5000/get-candidates
```

## Troubleshooting

### Database Connection Issues

If you get database connection errors:
1. Check if PostgreSQL service is running
2. Verify database name is `resume_screener`
3. Check credentials in `.env` file
4. Ensure database exists: `psql -U postgres -l` (should show resume_screener)

### spaCy Model Issues

If spaCy model is not found:
```bash
python -m spacy download en_core_web_sm
```

### Port Already in Use

If port 5000 is already in use, edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

