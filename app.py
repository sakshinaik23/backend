from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import get_db, engine, Base
from models import JobDescription, Candidate
from nlp_engine import extract_text_from_pdf, calculate_similarity

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_tables():
    """Create database tables if they don't exist."""
    Base.metadata.create_all(bind=engine)

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint."""
    return jsonify({
        "status": "success",
        "message": "Smart Resume Screener API is running",
        "version": "1.0.0"
    }), 200

@app.route('/upload-jd', methods=['POST'])
def upload_jd():
    """
    Upload job description.
    
    Input: {"description": "JD text here"}
    """
    try:
        data = request.get_json()
        
        if not data or 'description' not in data:
            return jsonify({
                "status": "error",
                "message": "Missing 'description' field in request body"
            }), 400
        
        description = data['description'].strip()
        
        if not description:
            return jsonify({
                "status": "error",
                "message": "Job description cannot be empty"
            }), 400
        
        # Get database session
        db: Session = next(get_db())
        
        # Create new job description
        job_description = JobDescription(description=description)
        db.add(job_description)
        db.commit()
        db.refresh(job_description)
        
        db.close()
        
        return jsonify({
            "status": "success",
            "message": "Job description uploaded successfully",
            "data": {
                "id": job_description.id,
                "created_at": job_description.created_at.isoformat() if job_description.created_at else None
            }
        }), 201
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error uploading job description: {str(e)}"
        }), 500

@app.route('/upload-resume', methods=['POST'])
def upload_resume():
    """
    Upload resume (PDF file).
    
    Input: PDF file in form data with key 'resume'
    """
    try:
        # Check if file is present in request
        if 'resume' not in request.files:
            return jsonify({
                "status": "error",
                "message": "No file provided. Please upload a PDF file with key 'resume'"
            }), 400
        
        file = request.files['resume']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                "status": "error",
                "message": "No file selected"
            }), 400
        
        # Check if file extension is allowed
        if not allowed_file(file.filename):
            return jsonify({
                "status": "error",
                "message": "Invalid file type. Only PDF files are allowed"
            }), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        unique_filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Save file
        file.save(filepath)
        
        # Get database session
        db: Session = next(get_db())
        
        # Get latest job description
        latest_jd = db.query(JobDescription).order_by(desc(JobDescription.created_at)).first()
        
        if not latest_jd:
            # Clean up uploaded file
            os.remove(filepath)
            db.close()
            return jsonify({
                "status": "error",
                "message": "No job description found. Please upload a job description first"
            }), 400
        
        # Extract text from PDF
        try:
            resume_text = extract_text_from_pdf(filepath)
            
            if not resume_text or len(resume_text.strip()) < 10:
                os.remove(filepath)
                db.close()
                return jsonify({
                    "status": "error",
                    "message": "Could not extract text from PDF. Please ensure the PDF contains readable text."
                }), 400
                
        except Exception as e:
            os.remove(filepath)
            db.close()
            return jsonify({
                "status": "error",
                "message": f"Error extracting text from PDF: {str(e)}"
            }), 500
        
        # Calculate similarity score
        try:
            score = calculate_similarity(latest_jd.description, resume_text)
        except Exception as e:
            os.remove(filepath)
            db.close()
            return jsonify({
                "status": "error",
                "message": f"Error calculating similarity: {str(e)}"
            }), 500
        
        # Store candidate in database
        candidate = Candidate(
            filename=filename,
            resume_text=resume_text,
            score=score
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
        
        db.close()
        
        return jsonify({
            "status": "success",
            "message": "Resume uploaded and processed successfully",
            "data": {
                "id": candidate.id,
                "filename": candidate.filename,
                "score": candidate.score,
                "uploaded_at": candidate.uploaded_at.isoformat() if candidate.uploaded_at else None
            }
        }), 201
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error uploading resume: {str(e)}"
        }), 500

@app.route('/get-candidates', methods=['GET'])
def get_candidates():
    """
    Get ranked candidates list (highest to lowest score).
    
    Returns: List of candidates with filename and score
    """
    try:
        # Get database session
        db: Session = next(get_db())
        
        # Get all candidates ordered by score (descending)
        candidates = db.query(Candidate).order_by(desc(Candidate.score)).all()
        
        # Format response
        candidates_list = []
        for candidate in candidates:
            candidates_list.append({
                "id": candidate.id,
                "filename": candidate.filename,
                "score": candidate.score,
                "uploaded_at": candidate.uploaded_at.isoformat() if candidate.uploaded_at else None
            })
        
        db.close()
        
        return jsonify({
            "status": "success",
            "message": f"Found {len(candidates_list)} candidate(s)",
            "data": candidates_list
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error retrieving candidates: {str(e)}"
        }), 500

@app.route('/get-latest-jd', methods=['GET'])
def get_latest_jd():
    """
    Get the latest job description.
    
    Returns: Latest job description details
    """
    try:
        # Get database session
        db: Session = next(get_db())
        
        # Get latest job description
        latest_jd = db.query(JobDescription).order_by(desc(JobDescription.created_at)).first()
        
        if not latest_jd:
            db.close()
            return jsonify({
                "status": "error",
                "message": "No job description found"
            }), 404
        
        result = {
            "id": latest_jd.id,
            "description": latest_jd.description,
            "created_at": latest_jd.created_at.isoformat() if latest_jd.created_at else None
        }
        
        db.close()
        
        return jsonify({
            "status": "success",
            "data": result
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error retrieving job description: {str(e)}"
        }), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file size too large error."""
    return jsonify({
        "status": "error",
        "message": "File size too large. Maximum size is 16MB"
    }), 413

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "status": "error",
        "message": "Endpoint not found"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500

if __name__ == '__main__':
    # Create tables on startup
    create_tables()
    print("Database tables created/verified successfully!")
    print("Starting Flask server on http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

