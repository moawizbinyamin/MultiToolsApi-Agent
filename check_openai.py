#!/usr/bin/env python3
"""
Script to test OpenAI API connection and available models
"""

from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def test_openai_connection():
    """Test OpenAI API connection and show available models"""
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment variables")
        print("Please add your OpenAI API key to the .env file:")
        print("OPENAI_API_KEY=your_actual_api_key_here")
        return False
    
    if api_key.startswith("sk-") and len(api_key) > 20:
        print("✅ OpenAI API key format looks correct")
    else:
        print("⚠️ OpenAI API key format might be incorrect")
        print("Expected format: sk-...")
    
    try:
        client = OpenAI(api_key=api_key)
        
        print("🔍 Testing OpenAI API connection...")
        
        # Test with a simple completion
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Hello, OpenAI is working!'"}
            ],
            max_tokens=10
        )
        
        result = response.choices[0].message.content.strip()
        print(f"✅ OpenAI API Test Response: {result}")
        
        # Show model info
        print("\n📊 Using Model: gpt-3.5-turbo")
        print("💰 Cost: ~$0.0015 per 1K tokens (input)")
        print("💰 Cost: ~$0.002 per 1K tokens (output)")
        print("⚡ Speed: Very fast responses")
        print("🎯 Perfect for: Short text analysis like roommate matching")
        
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API Error: {e}")
        return False

if __name__ == "__main__":
    success = test_openai_connection()
    
    if success:
        print(f"\n🎉 OpenAI setup is working perfectly!")
        print("Your AI agents are ready to analyze roommate matches!")
    else:
        print(f"\n🔧 Please fix the OpenAI API key and try again.")
