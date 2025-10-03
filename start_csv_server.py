#!/usr/bin/env python3
"""
Start NawaSheher CSV Backend Server
"""

import os
import sys
import subprocess
from dotenv import load_dotenv

def main():
    print("🚀 Starting NawaSheher CSV Backend...")
    
    # Check if .env file exists
    if not os.path.exists(".env"):
        print("⚠️  .env file not found. Creating from template...")
        create_env_template()
    
    # Load environment variables
    load_dotenv()
    
    # Check for required environment variables
    required_vars = ["GOOGLE_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("\n🔑 To get Google Gemini API key:")
        print("   Visit: https://makersuite.google.com/app/apikey")
        print("\n📝 Update your .env file with the required credentials.")
        return
    
    # Check if CSV files exist
    if not os.path.exists("roommate_profiles_with_auth.csv"):
        print("❌ roommate_profiles_with_auth.csv not found!")
        print("   Run: python update_csv_data.py")
        return
    
    if not os.path.exists("housing_listings.csv"):
        print("❌ housing_listings.csv not found!")
        print("   Run: python update_csv_data.py")
        return
    
    print("✅ CSV files found")
    print("✅ Environment configured")
    print("\n🌐 Starting server at: http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🔧 Admin Panel: http://localhost:8000/redoc")
    print("\n📊 Data Source: Local CSV Files")
    print("🔐 Authentication: Local CSV with hashed passwords")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Start the server
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main_csv:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Server stopped")

def create_env_template():
    """Create a template .env file"""
    template = """# NawaSheher Environment Variables

# Google Gemini API Key (Required for AI features)
# Get from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=your_google_api_key_here

# Frontend URL (for CORS)
REACT_APP_API_URL=http://localhost:8000
"""
    
    with open(".env", "w") as f:
        f.write(template)
    
    print("✅ Created .env template file")
    print("📝 Please update .env with your actual API keys")

if __name__ == "__main__":
    main()

