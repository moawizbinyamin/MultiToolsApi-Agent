"""
Agent Coordinator - Manages communication between Red Flag and Wingman agents
Ensures consistent and coordinated responses
"""

from typing import Dict, List, Any, Tuple
from .red_flag_agent import RedFlagAgent
from .wingman_agent import WingmanAgent
import asyncio
import time

class AgentCoordinator:
    def __init__(self):
        """Initialize the Agent Coordinator with both agents"""
        self.red_flag_agent = RedFlagAgent()
        self.wingman_agent = WingmanAgent()
        
    def analyze_match(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any], 
                     compatibility_score: float) -> Tuple[str, str]:
        """
        Coordinate analysis between Red Flag and Wingman agents for a single match
        
        Args:
            user_profile: Current user's profile data
            match_profile: Potential match's profile data
            compatibility_score: Overall compatibility score (0.0 to 1.0)
            
        Returns:
            Tuple[str, str]: (red_flag_warning, wingman_advice)
        """
        try:
            print(f"🤖 Analyzing match between {user_profile.get('name', 'User')} and {match_profile.get('name', 'Match')}")
            
            # Step 1: Red Flag Agent analyzes for conflicts
            print("🚩 Red Flag Agent analyzing...")
            red_flag = self.red_flag_agent.detect_red_flags(user_profile, match_profile)
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
            
            # Step 2: Wingman Agent provides advice based on red flag analysis
            print("🎯 Wingman Agent providing advice...")
            wingman_advice = self.wingman_agent.get_wingman_advice(
                user_profile, match_profile, compatibility_score, red_flag
            )
            
            print(f"✅ Analysis complete - Red Flag: '{red_flag}', Advice: '{wingman_advice}'")
            
            return red_flag, wingman_advice
            
        except Exception as e:
            print(f"❌ Agent Coordinator error: {e}")
            return "Unable to analyze", "Communication is key for any match!"
    
    def analyze_matches_batch(self, user_profile: Dict[str, Any], 
                             matches: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        Coordinate analysis for multiple matches with optimized batch processing
        
        Args:
            user_profile: Current user's profile data
            matches: List of potential matches with compatibility scores
            
        Returns:
            List[Dict[str, str]]: List of agent analyses for each match
        """
        try:
            print(f"🤖 Batch analyzing {len(matches)} matches for {user_profile.get('name', 'User')}")
            
            # Step 1: Batch process red flags
            print("🚩 Red Flag Agent batch analysis...")
            red_flags = self.red_flag_agent.batch_detect_red_flags(user_profile, matches)
            
            # Delay between agent calls to respect rate limits
            time.sleep(2.0)  # Increased delay for free tier
            
            # Step 2: Batch process wingman advice using red flag results
            print("🎯 Wingman Agent batch advice...")
            wingman_advice_list = self.wingman_agent.batch_get_wingman_advice(
                user_profile, matches, red_flags
            )
            
            # Combine results
            agent_analyses = []
            for i in range(len(matches)):
                analysis = {
                    'red_flag': red_flags[i] if i < len(red_flags) else "Unable to analyze",
                    'wingman_advice': wingman_advice_list[i] if i < len(wingman_advice_list) else "Communication is key!"
                }
                agent_analyses.append(analysis)
            
            print(f"✅ Batch analysis complete for {len(agent_analyses)} matches")
            return agent_analyses
            
        except Exception as e:
            print(f"❌ Agent Coordinator batch error: {e}")
            # Return fallback responses
            return [
                {
                    'red_flag': "Unable to analyze",
                    'wingman_advice': "Great potential - get to know each other!"
                }
                for _ in matches
            ]
    
    def get_agent_summary(self) -> Dict[str, str]:
        """
        Get summary of agent capabilities
        
        Returns:
            Dict[str, str]: Summary of what each agent does
        """
        return {
            'red_flag_agent': "Detects lifestyle conflicts and compatibility issues",
            'wingman_agent': "Provides match insights and practical compromise suggestions",
            'coordinator': "Ensures consistent analysis between both agents"
        }
