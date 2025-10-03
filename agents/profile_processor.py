from typing import Dict, Any
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
import json
import os

class ProfileProcessor:
    """
    Multi-agent system for processing roommate profile data using Gemini Flash
    """
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.3,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
    async def process_form_data(self, form_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Process structured form data through multi-agent system
        """
        
        # Agent 1: Data Validator
        validated_data = await self._validate_data(form_data)
        
        # Agent 2: Profile Enhancer
        enhanced_data = await self._enhance_profile(validated_data)
        
        # Agent 3: Compatibility Analyzer
        compatibility_data = await self._analyze_compatibility(enhanced_data)
        
        # Agent 4: Profile Formatter
        final_profile = await self._format_profile(enhanced_data, compatibility_data, user_id)
        
        return final_profile
    
    async def _validate_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent 1: Validate and normalize input data
        """
        system_prompt = """
        You are a data validation agent for a roommate matching system.
        Validate and normalize the following data according to the specified schema:
        
        Valid values:
        - sleep_schedule: "Flexible", "Early riser", "Night owl"
        - cleanliness: "Tidy", "Average", "Messy"
        - noise_tolerance: "Quiet", "Moderate", "Loud ok"
        - study_habits: "Late-night study", "Online classes", "Room study", "Library"
        - food_pref: "Veg", "Non-veg", "Flexible"
        - role: "provider", "seeker"
        
        Return the validated data in JSON format.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Validate this data: {json.dumps(data, indent=2)}")
        ]
        
        response = await self.llm.ainvoke(messages)
        validated_data = json.loads(response.content)
        
        return validated_data
    
    async def _enhance_profile(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent 2: Enhance profile with additional insights
        """
        system_prompt = """
        You are a profile enhancement agent. Based on the user's preferences,
        suggest additional personality traits and compatibility factors.
        
        Consider:
        - Lifestyle compatibility
        - Communication style
        - Social preferences
        - Study/work habits
        - Cleanliness standards
        - Noise preferences
        
        Add these insights to the profile data.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Enhance this profile: {json.dumps(data, indent=2)}")
        ]
        
        response = await self.llm.ainvoke(messages)
        enhanced_data = json.loads(response.content)
        
        return enhanced_data
    
    async def _analyze_compatibility(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent 3: Analyze compatibility factors
        """
        system_prompt = """
        You are a compatibility analysis agent. Analyze the user's profile
        and generate compatibility scores and factors for matching.
        
        Generate:
        - Compatibility matrix
        - Preferred roommate traits
        - Deal breakers
        - Flexibility scores
        
        Return structured compatibility data.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze compatibility for: {json.dumps(data, indent=2)}")
        ]
        
        response = await self.llm.ainvoke(messages)
        compatibility_data = json.loads(response.content)
        
        return compatibility_data
    
    async def _format_profile(self, enhanced_data: Dict[str, Any], 
                            compatibility_data: Dict[str, Any], 
                            user_id: str) -> Dict[str, Any]:
        """
        Agent 4: Format final profile for database
        """
        system_prompt = """
        You are a profile formatting agent. Create the final structured profile
        that matches the database schema.
        
        Required fields:
        - id: Generate unique ID (R-XXX format)
        - raw_profile_text: Natural language description
        - city, area, budget_PKR
        - sleep_schedule, cleanliness, noise_tolerance
        - study_habits, food_pref, role
        - user_id
        
        Include all validated data and enhancements.
        """
        
        combined_data = {
            "enhanced_data": enhanced_data,
            "compatibility_data": compatibility_data,
            "user_id": user_id
        }
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Format final profile: {json.dumps(combined_data, indent=2)}")
        ]
        
        response = await self.llm.ainvoke(messages)
        final_profile = json.loads(response.content)
        
        return final_profile
