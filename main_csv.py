#!/usr/bin/env python3
"""
NawaSheher FastAPI Backend with CSV Data
Local file-based roommate matching system
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, List, Optional
import os
import sys
from dotenv import load_dotenv

# Add data directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'data'))

from data.csv_manager import csv_manager
from agents.match_scorer import MatchScorerAgent
from agents.agent_coordinator import AgentCoordinator
from agents.room_hunter_agent import RoomHunterAgent
from agents.specialized.profile_analyzer import ProfileAnalyzerAgent
from agents.specialized.match_optimizer import MatchOptimizerAgent
from agents.specialized.security_agent import SecurityAgent
from config.settings import config

# Load environment variables
load_dotenv()

app = FastAPI(
    title="NawaSheher API",
    description="Local CSV-based roommate matching system",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize matching agents
match_scorer = MatchScorerAgent()
agent_coordinator = AgentCoordinator()
room_hunter = RoomHunterAgent()  # Initialize Room Hunter Agent

# Initialize specialized agents
profile_analyzer = ProfileAnalyzerAgent()
match_optimizer = MatchOptimizerAgent()
security_agent = SecurityAgent()

# Register agents with coordinator
agent_coordinator.register_agent(profile_analyzer)
agent_coordinator.register_agent(match_optimizer)
agent_coordinator.register_agent(security_agent)

# Pydantic Models
class UserSignUp(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ProfileFormData(BaseModel):
    city: str
    area: str
    budget_pkr: int
    sleep_schedule: str
    cleanliness: str
    noise_tolerance: str
    study_habits: str
    food_pref: str
    role: str
    raw_profile_text: str = ""

class ChatProfileData(BaseModel):
    user_id: str
    raw_text: str

# Authentication Routes
@app.post("/api/auth/signup")
async def signup(user_data: UserSignUp):
    """Create a new user account"""
    try:
        print(f"🔍 Signup attempt for: {user_data.email}")
        
        user_id = csv_manager.create_user({
            'name': user_data.name,
            'email': user_data.email,
            'password': user_data.password,
            'role': '',  # Will be set when completing profile
            'city': '',
            'area': '',
            'budget_PKR': 0,
            'sleep_schedule': '',
            'cleanliness': '',
            'noise_tolerance': '',
            'study_habits': '',
            'food_pref': '',
            'raw_profile_text': ''
        })
        
        print(f"✅ User created with ID: {user_id}")
        
        return {
            "success": True,
            "message": "Account created successfully",
            "user_id": user_id
        }
    
    except ValueError as e:
        print(f"❌ Signup error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Unexpected signup error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/auth/login")
async def login(credentials: UserLogin):
    """Authenticate user login"""
    try:
        print(f"🔍 Login attempt for: {credentials.email}")
        
        user = csv_manager.authenticate_user(credentials.email, credentials.password)
        
        if not user:
            print(f"❌ Invalid credentials for: {credentials.email}")
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        print(f"✅ Login successful for: {user['name']} ({user['id']})")
        
        return {
            "success": True,
            "message": "Login successful",
            "user": {
                "id": user['id'],
                "name": user['name'],
                "email": user['email']
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Unexpected login error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Profile Routes
@app.get("/api/profile/{user_id}")
async def get_profile(user_id: str):
    """Get user profile by ID"""
    try:
        print(f"🔍 Getting profile for user: {user_id}")
        
        user = csv_manager.get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "success": True,
            "profile": user
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error getting profile: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/profile/create")
async def create_profile(profile_data: ProfileFormData):
    """Create/update user profile from form"""
    try:
        # This endpoint expects user_id to be passed in the profile data
        # For now, we'll use the first available user or create a new one
        
        print(f"🔍 Creating profile: {profile_data}")
        
        # For form-based profile creation, we need a user_id
        # This should be passed from the frontend after authentication
        
        return {
            "success": True,
            "message": "Profile creation endpoint - requires user_id"
        }
    
    except Exception as e:
        print(f"❌ Error creating profile: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.put("/api/profile/{user_id}")
async def update_profile(user_id: str, profile_data: ProfileFormData):
    """Update user profile"""
    try:
        print(f"🔍 Updating profile for user: {user_id}")
        
        success = csv_manager.update_user_profile(user_id, {
            'city': profile_data.city,
            'area': profile_data.area,
            'budget_PKR': profile_data.budget_pkr,
            'sleep_schedule': profile_data.sleep_schedule,
            'cleanliness': profile_data.cleanliness,
            'noise_tolerance': profile_data.noise_tolerance,
            'study_habits': profile_data.study_habits,
            'food_pref': profile_data.food_pref,
            'role': profile_data.role,
            'raw_profile_text': profile_data.raw_profile_text
        })
        
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        print(f"✅ Profile updated for user: {user_id}")
        
        return {
            "success": True,
            "message": "Profile updated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error updating profile: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/profile/{user_id}/complete")
async def check_profile_complete(user_id: str):
    """Check if user has a complete profile"""
    try:
        is_complete = csv_manager.has_complete_profile(user_id)
        
        return {
            "success": True,
            "is_complete": is_complete
        }
    
    except Exception as e:
        print(f"❌ Error checking profile completeness: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Matching Routes
@app.get("/api/matches/{user_id}")
async def get_user_matches(user_id: str, limit: int = 10, offset: int = 0):
    """Get compatible roommate matches for a user"""
    try:
        print(f"🔍 Getting matches for user: {user_id} (limit: {limit}, offset: {offset})")
        
        # Get user profile
        user_profile = csv_manager.get_user_by_id(user_id)
        if not user_profile:
            raise HTTPException(status_code=404, detail="User not found")
        
        print(f"👤 User profile: {user_profile['name']} - {user_profile['role']} in {user_profile['city']}")
        
        # Get compatible roles
        user_role = user_profile.get('role', '')
        if user_role == 'seeker':
            compatible_roles = ['provider']
        elif user_role == 'provider':
            compatible_roles = ['seeker']
        else:
            compatible_roles = ['seeker', 'provider']
        
        # Get filtered profiles
        city = user_profile.get('city', '')
        filtered_profiles = csv_manager.get_filtered_roommate_profiles(
            city=city,
            roles=compatible_roles
        )
        
        # Remove the user's own profile
        filtered_profiles = [p for p in filtered_profiles if p['id'] != user_id]
        
        print(f"🔍 Found {len(filtered_profiles)} potential matches in {city}")
        
        # Calculate compatibility scores for all matches first
        all_matches = match_scorer.find_matches(user_profile, filtered_profiles, len(filtered_profiles))
        
        # Apply pagination - get the requested slice
        start_idx = offset
        end_idx = offset + limit
        matches = all_matches[start_idx:end_idx]
        
        print(f"📄 Returning matches {start_idx}-{min(end_idx-1, len(all_matches)-1)} of {len(all_matches)} total")
        
        # Convert MatchResult objects to dictionaries for JSON serialization
        serialized_matches = []
        for match in matches:
            serialized_match = {
                "profile": match.profile,
                "compatibility_score": match.compatibility_score.overall_score,
                "match_factors": {
                    "sleep_schedule": match.compatibility_score.sleep_compatibility * 100,
                    "cleanliness": match.compatibility_score.cleanliness_compatibility * 100,
                    "noise_tolerance": match.compatibility_score.noise_compatibility * 100,
                    "study_habits": match.compatibility_score.study_compatibility * 100,
                    "budget": match.compatibility_score.budget_compatibility * 100,
                    "location": match.compatibility_score.location_compatibility * 100,
                    "lifestyle": match.compatibility_score.lifestyle_compatibility * 100
                },
                "match_reasons": match.match_reasons,
                "potential_issues": match.potential_issues
            }
            serialized_matches.append(serialized_match)
        
        # Get AI agent analyses only for initial request (offset = 0, top 3 matches)
        if offset == 0 and len(serialized_matches) > 0:
            print(f"🤖 Running AI agent analysis for {len(serialized_matches)} initial matches...")
            
            try:
                # Analyze all initial matches (top 3)
                agent_analyses = agent_coordinator.analyze_matches_batch(user_profile, serialized_matches)
                
                # Add agent insights to all matches
                for i, match in enumerate(serialized_matches):
                    if i < len(agent_analyses):
                        match["red_flag"] = agent_analyses[i]["red_flag"]
                        match["wingman_advice"] = agent_analyses[i]["wingman_advice"]
                    else:
                        match["red_flag"] = "No analysis available"
                        match["wingman_advice"] = "Great potential - get to know each other!"
                        
            except Exception as e:
                print(f"❌ AI agent analysis failed: {e}")
                # Add fallback responses if AI fails
                for match in serialized_matches:
                    match["red_flag"] = "Analysis unavailable"
                    match["wingman_advice"] = "Communication is key for any match!"
        else:
            # For additional matches (offset > 0), add placeholder responses
            for match in serialized_matches:
                match["red_flag"] = "Click 'Load More' for AI analysis"
                match["wingman_advice"] = "AI insights available on demand"
        
        print(f"✅ Returning {len(serialized_matches)} scored matches")
        
        return {
            "success": True,
            "matches": serialized_matches
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error getting matches: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/matches/{user_id}/analyze")
async def analyze_additional_matches(user_id: str, match_indices: List[int]):
    """Analyze additional matches with AI agents on demand"""
    try:
        print(f"🤖 Analyzing additional matches for user: {user_id}, indices: {match_indices}")
        
        # Get user profile
        user_profile = csv_manager.get_user_by_id(user_id)
        if not user_profile:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get compatible roles and filtered profiles (same logic as main endpoint)
        user_role = user_profile.get('role', '')
        if user_role == 'seeker':
            compatible_roles = ['provider']
        elif user_role == 'provider':
            compatible_roles = ['seeker']
        else:
            compatible_roles = ['seeker', 'provider']
        
        city = user_profile.get('city', '')
        filtered_profiles = csv_manager.get_filtered_roommate_profiles(
            city=city,
            roles=compatible_roles
        )
        
        # Remove the user's own profile
        filtered_profiles = [p for p in filtered_profiles if p['id'] != user_id]
        
        # Get matches using the same scoring logic
        matches = match_scorer.find_matches(user_profile, filtered_profiles, len(filtered_profiles))
        
        # Convert to serialized format
        serialized_matches = []
        for match in matches:
            serialized_match = {
                "profile": match.profile,
                "compatibility_score": match.compatibility_score.overall_score,
                "match_factors": {
                    "sleep_schedule": match.compatibility_score.sleep_compatibility * 100,
                    "cleanliness": match.compatibility_score.cleanliness_compatibility * 100,
                    "noise_tolerance": match.compatibility_score.noise_compatibility * 100,
                    "study_habits": match.compatibility_score.study_compatibility * 100,
                    "budget": match.compatibility_score.budget_compatibility * 100,
                    "location": match.compatibility_score.location_compatibility * 100,
                    "lifestyle": match.compatibility_score.lifestyle_compatibility * 100
                },
                "match_reasons": match.match_reasons,
                "potential_issues": match.potential_issues
            }
            serialized_matches.append(serialized_match)
        
        # Analyze only the requested matches
        matches_to_analyze = []
        valid_indices = []
        
        for idx in match_indices:
            if 0 <= idx < len(serialized_matches):
                matches_to_analyze.append(serialized_matches[idx])
                valid_indices.append(idx)
        
        if matches_to_analyze:
            print(f"🤖 Running AI analysis for {len(matches_to_analyze)} additional matches...")
            agent_analyses = agent_coordinator.analyze_matches_batch(user_profile, matches_to_analyze)
            
            # Return the analyses mapped to their indices
            analyses_result = {}
            for i, idx in enumerate(valid_indices):
                if i < len(agent_analyses):
                    analyses_result[idx] = {
                        "red_flag": agent_analyses[i]["red_flag"],
                        "wingman_advice": agent_analyses[i]["wingman_advice"]
                    }
                else:
                    analyses_result[idx] = {
                        "red_flag": "Analysis failed",
                        "wingman_advice": "Please try again"
                    }
            
            return {
                "success": True,
                "analyses": analyses_result
            }
        else:
            return {
                "success": False,
                "error": "No valid match indices provided"
            }
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error analyzing additional matches: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Data Routes
@app.get("/api/profiles")
async def get_all_profiles():
    """Get all roommate profiles"""
    try:
        profiles = csv_manager.get_all_roommate_profiles()
        
        return {
            "success": True,
            "profiles": profiles,
            "count": len(profiles)
        }
    
    except Exception as e:
        print(f"❌ Error getting profiles: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/listings")
async def get_house_listings(city: str = None):
    """Get house listings"""
    try:
        if city:
            listings = csv_manager.get_house_listings_by_city(city)
        else:
            listings = csv_manager.get_all_house_listings()
        
        return {
            "success": True,
            "listings": listings,
            "count": len(listings)
        }
    
    except Exception as e:
        print(f"❌ Error getting listings: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/room-recommendations/{user_id}")
async def get_room_recommendations(user_id: str, top_n: int = 3):
    """Get AI-powered room recommendations for a user"""
    try:
        print(f"🏠 Getting room recommendations for user: {user_id}")

        # Get user profile
        user_profile = csv_manager.get_user_by_id(user_id)
        if not user_profile:
            raise HTTPException(status_code=404, detail="User not found")

        print(f"👤 User profile: {user_profile['name']} - {user_profile['role']} in {user_profile['city']}")
        print(f"🔍 Debug - Raw role value: '{user_profile.get('role', 'NOT_FOUND')}'")
        print(f"🔍 Debug - Role type: {type(user_profile.get('role', ''))}")

        # Check if user is a provider - they don't need room recommendations
        user_role = user_profile.get('role', '').lower()
        print(f"🔍 Debug - Lowercase role: '{user_role}'")
        
        # Handle empty role case
        if not user_role or user_role.strip() == '':
            print(f"⚠️ User role is empty - treating as incomplete profile")
            return {
                "success": True,
                "recommendations": [],
                "user_profile": {
                    "name": user_profile.get('name'),
                    "city": user_profile.get('city'),
                    "area": user_profile.get('area'),
                    "budget_PKR": user_profile.get('budget_PKR'),
                    "role": user_profile.get('role')
                },
                "total_listings_analyzed": 0,
                "message": "Please complete your profile to get room recommendations"
            }
        
        if user_role == 'provider':
            print(f"ℹ️ User is a provider - returning empty recommendations")
            return {
                "success": True,
                "recommendations": [],
                "user_profile": {
                    "name": user_profile.get('name'),
                    "city": user_profile.get('city'),
                    "area": user_profile.get('area'),
                    "budget_PKR": user_profile.get('budget_PKR'),
                    "role": user_profile.get('role')
                },
                "total_listings_analyzed": 0,
                "message": "Providers don't need room recommendations - they offer places to others"
            }

        # Get all available listings
        all_listings = csv_manager.get_all_house_listings()
        print(f"🏘️ Found {len(all_listings)} total listings")

        # Use Room Hunter Agent to find recommendations
        recommendations = room_hunter.find_room_recommendations(user_profile, all_listings, top_n)

        print(f"✅ Found {len(recommendations)} room recommendations")

        return {
            "success": True,
            "recommendations": recommendations,
            "user_profile": {
                "name": user_profile.get('name'),
                "city": user_profile.get('city'),
                "area": user_profile.get('area'),
                "budget_PKR": user_profile.get('budget_PKR'),
                "role": user_profile.get('role')
            },
            "total_listings_analyzed": len(all_listings)
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error getting room recommendations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Chat Routes (placeholder)
@app.post("/api/chat")
async def chat_with_agent(chat_data: ChatProfileData):
    """Chat with AI agent to create profile"""
    try:
        return {
            "success": True,
            "message": "Chat functionality - coming soon",
            "response": "Hello! I'm here to help you create your profile. This feature is under development."
        }
    
    except Exception as e:
        print(f"❌ Error in chat: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# System Routes
@app.get("/api/stats")
async def get_system_stats():
    """Get system statistics"""
    try:
        stats = csv_manager.get_stats()
        
        return {
            "success": True,
            "stats": stats
        }
    
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "NawaSheher API - Local CSV Backend",
        "version": "2.0.0",
        "status": "running",
        "data_source": "local_csv"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        stats = csv_manager.get_stats()
        
        return {
            "status": "healthy",
            "data_files": {
                "roommate_profiles": stats['total_users'],
                "house_listings": stats['total_listings']
            },
            "timestamp": stats['last_updated']
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

@app.get("/api/agents/status")
async def get_agent_status():
    """Get status of all agents"""
    try:
        agent_status = agent_coordinator.get_all_agent_status()
        return {
            "success": True,
            "agents": agent_status,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/api/agents/workflow")
async def execute_workflow(request: dict):
    """Execute a multi-agent workflow"""
    try:
        workflow_id = request.get("workflow_id", f"workflow_{datetime.now().timestamp()}")
        input_data = request.get("input_data", {})
        agent_configs = request.get("agent_configs", [])
        
        # Execute workflow
        result = await agent_coordinator.execute_workflow(
            workflow_id, 
            input_data, 
            agent_configs
        )
        
        return {
            "success": result.success,
            "workflow_id": result.workflow_id,
            "results": result.results,
            "execution_time": result.execution_time,
            "status": result.status.value,
            "error": result.error,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/api/agents/security/validate")
async def validate_api_keys():
    """Validate API keys using Security Agent"""
    try:
        input_data = {
            "action": "validate_api_keys",
            "api_keys": ["OPENAI_API_KEY", "GEMINI_API_KEY"]
        }
        
        result = await security_agent.run(input_data)
        
        return {
            "success": result.success,
            "data": result.data,
            "error": result.error,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/config")
async def get_configuration():
    """Get application configuration (without sensitive data)"""
    try:
        config_dict = config.to_dict()
        return {
            "success": True,
            "config": config_dict,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting NawaSheher CSV Backend...")
    print("📊 Using local CSV files for data")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "main_csv:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
