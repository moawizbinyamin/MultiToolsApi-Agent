"""
Wingman Agent - Provides transparent match insights and compromise suggestions
Uses OpenAI GPT to explain why matches work and suggest solutions
"""

from openai import OpenAI
import os
import time
from typing import Dict, List, Any, Tuple
from dotenv import load_dotenv

load_dotenv()

class WingmanAgent:
    def __init__(self):
        """Initialize the Wingman Agent with OpenAI"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        # Use most cost-effective model
        self.model = "gpt-3.5-turbo"
        
        # System prompt for wingman advice
        self.system_prompt = """
You are a Wingman Agent that provides helpful insights about roommate matches.

Your job is to explain why a match works well OR suggest practical compromises for conflicts.

IMPORTANT RULES:
1. Keep responses SHORT (max 20-25 words)
2. Be positive and solution-focused
3. For good matches: highlight the best compatibility factor
4. For challenging matches: suggest ONE practical compromise
5. Use friendly, encouraging language
6. Focus on actionable advice

Examples for GOOD matches:
- "💫 Perfect match! Both night owls who love quiet study time"
- "🎯 Great fit: Similar cleanliness standards and flexible food habits"
- "✨ Solid choice: Compatible sleep schedules and study preferences"

Examples for CHALLENGING matches:
- "💡 Try: Set quiet hours 10pm-8am for different sleep schedules"
- "🤝 Compromise: Designate clean/messy zones in shared spaces"
- "📅 Solution: Create study schedule to avoid noise conflicts"
"""

    def get_wingman_advice(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any], 
                          compatibility_score: float, red_flag: str = "") -> str:
        """
        Generate wingman advice for a potential match
        
        Args:
            user_profile: Current user's profile data
            match_profile: Potential match's profile data
            compatibility_score: Overall compatibility score (0.0 to 1.0)
            red_flag: Any red flag detected by Red Flag Agent
            
        Returns:
            str: Short wingman advice or insight
        """
        try:
            # Determine if this is a good match or needs compromise
            is_good_match = compatibility_score >= 0.7 and "No major red flags" in red_flag
            
            prompt = f"""
{self.system_prompt}

USER PROFILE:
- Sleep: {user_profile.get('sleep_schedule', 'Unknown')}
- Cleanliness: {user_profile.get('cleanliness', 'Unknown')}
- Noise tolerance: {user_profile.get('noise_tolerance', 'Unknown')}
- Study habits: {user_profile.get('study_habits', 'Unknown')}
- Food preference: {user_profile.get('food_pref', 'Unknown')}
- Role: {user_profile.get('role', 'Unknown')}

MATCH PROFILE:
- Sleep: {match_profile.get('sleep_schedule', 'Unknown')}
- Cleanliness: {match_profile.get('cleanliness', 'Unknown')}
- Noise tolerance: {match_profile.get('noise_tolerance', 'Unknown')}
- Study habits: {match_profile.get('study_habits', 'Unknown')}
- Food preference: {match_profile.get('food_pref', 'Unknown')}
- Role: {match_profile.get('role', 'Unknown')}

COMPATIBILITY SCORE: {compatibility_score:.0%}
RED FLAG DETECTED: {red_flag}

{"Generate positive insight highlighting the best compatibility factors (under 25 words)." if is_good_match else "Suggest ONE practical compromise to address the main conflict (under 25 words)."}
"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=60,  # Keep responses short for cost efficiency
                temperature=0.7
            )
            advice = response.choices[0].message.content.strip()
            
            # Ensure response is not too long
            if len(advice) > 120:
                advice = advice[:117] + "..."
                
            return advice
            
        except Exception as e:
            print(f"❌ Wingman Agent error: {e}")
            return "Great potential - communication is key!"

    def batch_get_wingman_advice(self, user_profile: Dict[str, Any], matches: List[Dict[str, Any]], 
                                red_flags: List[str]) -> List[str]:
        """
        Generate wingman advice for multiple matches
        
        Args:
            user_profile: Current user's profile data
            matches: List of potential matches with compatibility scores
            red_flags: List of red flags from Red Flag Agent
            
        Returns:
            List[str]: List of wingman advice for each match
        """
        advice_list = []
        
        for i, match in enumerate(matches):
            match_profile = match.get('profile', {})
            compatibility_score = match.get('compatibility_score', 0.0)
            red_flag = red_flags[i] if i < len(red_flags) else "No analysis available"
            
            advice = self.get_wingman_advice(user_profile, match_profile, compatibility_score, red_flag)
            advice_list.append(advice)
            
            # Add delay between requests to respect free tier rate limits
            if i < len(matches) - 1:  # Don't delay after the last request
                time.sleep(0.5)  # 500ms delay between requests
            
        return advice_list
