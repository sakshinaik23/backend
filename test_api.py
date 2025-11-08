"""
Simple test script to test the API endpoints.
Make sure the Flask server is running before executing this script.
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test health check endpoint."""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 200

def test_upload_jd():
    """Test upload job description endpoint."""
    print("Testing upload job description...")
    jd_text = """
    We are looking for a talented Python Developer with experience in Flask, 
    REST APIs, and database management. The ideal candidate should have:
    - Strong Python programming skills
    - Experience with Flask framework
    - Knowledge of PostgreSQL
    - Understanding of NLP and machine learning
    - Good problem-solving abilities
    """
    response = requests.post(
        f"{BASE_URL}/upload-jd",
        json={"description": jd_text}
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 201

def test_get_latest_jd():
    """Test get latest job description endpoint."""
    print("Testing get latest job description...")
    response = requests.get(f"{BASE_URL}/get-latest-jd")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

def test_upload_resume(pdf_path):
    """Test upload resume endpoint."""
    print(f"Testing upload resume: {pdf_path}...")
    try:
        with open(pdf_path, 'rb') as f:
            response = requests.post(
                f"{BASE_URL}/upload-resume",
                files={'resume': f}
            )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}\n")
        return response.status_code == 201
    except FileNotFoundError:
        print(f"File not found: {pdf_path}\n")
        return False

def test_get_candidates():
    """Test get candidates endpoint."""
    print("Testing get candidates...")
    response = requests.get(f"{BASE_URL}/get-candidates")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

if __name__ == "__main__":
    print("=" * 50)
    print("API Testing Script")
    print("=" * 50)
    print()
    
    # Test health check
    if not test_health_check():
        print("❌ Health check failed. Is the server running?")
        exit(1)
    
    # Test upload JD
    if not test_upload_jd():
        print("❌ Upload JD failed")
        exit(1)
    
    # Test get latest JD
    if not test_get_latest_jd():
        print("❌ Get latest JD failed")
        exit(1)
    
    # Test get candidates (should return empty list if no resumes uploaded)
    test_get_candidates()
    
    # Test upload resume (uncomment and provide path to a test PDF)
    # test_upload_resume("path/to/test_resume.pdf")
    
    print("=" * 50)
    print("Basic tests completed!")
    print("=" * 50)
    print("\nNote: To test resume upload, uncomment the line in test_upload_resume()")
    print("and provide a path to a test PDF file.")

