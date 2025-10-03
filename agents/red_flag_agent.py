"""
Red Flag Agent - Detects lifestyle conflicts between roommate profiles
Uses OpenAI GPT to identify potential compatibility issues
"""

from openai import OpenAI
import os
import time
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

class RedFlagAgent:
    def __init__(self):
        """Initialize the Red Flag Agent with OpenAI"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        # Use most cost-effective model
        self.model = "gpt-3.5-turbo"
        
        # System prompt for red flag detection
        self.system_prompt = """
You are a Red Flag Agent that detects lifestyle conflicts between potential roommates.

Your job is to analyze two roommate profiles and identify potential red flags or conflicts.

Focus on detecting conflicts in:
- Sleep schedules (early riser vs night owl)
- Noise tolerance (quiet vs loud environments)
- Cleanliness standards (tidy vs messy)
- Study habits (library vs room study, late night vs early morning)
- Food preferences and cooking habits
- Social habits and lifestyle choices

IMPORTANT RULES:
1. Keep responses SHORT (max 15-20 words)
2. Only mention SERIOUS conflicts, not minor differences
3. If no major conflicts, respond with "No major red flags detected"
4. Use casual, friendly language
5. Focus on practical daily life conflicts

Examples:
- "⚠️ Sleep conflict: You're an early riser, they study till 3am"
- "🔇 Noise issue: You need quiet, they're okay with loud music"
- "🧹 Cleanliness gap: You're tidy, they're comfortable with mess"
- "No major red flags detected"
"""

    def detect_red_flags(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any]) -> str:
        """
        Detect red flags between user and potential match
        
        Args:
            user_profile: Current user's profile data
            match_profile: Potential match's profile data
            
        Returns:
            str: Short red flag warning or "No major red flags detected"
        """
        try:
            # Create comparison prompt
            prompt = f"""
{self.system_prompt}

USER PROFILE:
- Sleep: {user_profile.get('sleep_schedule', 'Unknown')}
- Cleanliness: {user_profile.get('cleanliness', 'Unknown')}
- Noise tolerance: {user_profile.get('noise_tolerance', 'Unknown')}
- Study habits: {user_profile.get('study_habits', 'Unknown')}
- Food preference: {user_profile.get('food_pref', 'Unknown')}
- Role: {user_profile.get('role', 'Unknown')}
- Description: {user_profile.get('raw_profile_text', 'No description')}

POTENTIAL MATCH PROFILE:
- Sleep: {match_profile.get('sleep_schedule', 'Unknown')}
- Cleanliness: {match_profile.get('cleanliness', 'Unknown')}
- Noise tolerance: {match_profile.get('noise_tolerance', 'Unknown')}
- Study habits: {match_profile.get('study_habits', 'Unknown')}
- Food preference: {match_profile.get('food_pref', 'Unknown')}
- Role: {match_profile.get('role', 'Unknown')}
- Description: {match_profile.get('raw_profile_text', 'No description')}

Analyze these profiles and identify the MOST SERIOUS lifestyle conflict (if any). Keep it under 20 words.
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,  # Keep responses short for cost efficiency
                temperature=0.7
            )
            red_flag = response.choices[0].message.content.strip()
            
            # Ensure response is not too long
            if len(red_flag) > 100:
                red_flag = red_flag[:97] + "..."
                
            return red_flag
            
        except Exception as e:
            print(f"❌ Red Flag Agent error: {e}")
            return "Unable to analyze compatibility"

    def batch_detect_red_flags(self, user_profile: Dict[str, Any], matches: List[Dict[str, Any]]) -> List[str]:
        """
        Detect red flags for multiple matches
        
        Args:
            user_profile: Current user's profile data
            matches: List of potential matches
            
        Returns:
            List[str]: List of red flag warnings for each match
        """
        red_flags = []
        
        for i, match in enumerate(matches):
            match_profile = match.get('profile', {})
            red_flag = self.detect_red_flags(user_profile, match_profile)
            red_flags.append(red_flag)
            
            # Add delay between requests to respect free tier rate limits
            if i < len(matches) - 1:  # Don't delay after the last request
                time.sleep(0.5)  # 500ms delay between requests
            
        return red_flags
