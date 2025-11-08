"""
Script to set up the PostgreSQL database.
Run this script to create the database and tables.
"""

from database import engine, Base
from models import JobDescription, Candidate

def setup_database():
    """Create all database tables."""
    try:
        print("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully!")
        print("\nTables created:")
        print("  - job_descriptions")
        print("  - candidates")
    except Exception as e:
        print(f"✗ Error creating database tables: {str(e)}")
        print("\nPlease ensure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'resume_screener' exists")
        print("  3. Database credentials in .env file are correct")

if __name__ == '__main__':
    setup_database()

