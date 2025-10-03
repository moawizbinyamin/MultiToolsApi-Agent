"""
Profile Analyzer Agent - Analyzes user profiles for compatibility insights
Provides detailed analysis of user preferences, lifestyle, and compatibility factors
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from ..core.base_agent import BaseAgent, AgentResult, AgentPriority

class ProfileAnalyzerAgent(BaseAgent):
    """
    Analyzes user profiles and extracts key compatibility factors
    Provides insights for better matching algorithms
    """
    
    def __init__(self):
        super().__init__(
            name="ProfileAnalyzer",
            priority=AgentPriority.HIGH,
            max_retries=2,
            timeout=15.0
        )
        self.logger.info("ProfileAnalyzer Agent initialized")
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate that input contains required profile data"""
        required_fields = ['user_profile']
        return all(field in input_data for field in required_fields)
    
    async def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """Analyze user profile and extract compatibility insights"""
        try:
            user_profile = input_data['user_profile']
            
            # Extract key analysis components
            lifestyle_analysis = self._analyze_lifestyle(user_profile)
            preference_analysis = self._analyze_preferences(user_profile)
            compatibility_factors = self._extract_compatibility_factors(user_profile)
            risk_factors = self._identify_risk_factors(user_profile)
            
            analysis_result = {
                'lifestyle_profile': lifestyle_analysis,
                'preference_profile': preference_analysis,
                'compatibility_factors': compatibility_factors,
                'risk_factors': risk_factors,
                'compatibility_score_components': self._calculate_compatibility_components(user_profile),
                'recommendation_insights': self._generate_recommendation_insights(user_profile)
            }
            
            return AgentResult(
                success=True,
                data=analysis_result,
                metadata={
                    'analysis_timestamp': datetime.now().isoformat(),
                    'profile_id': user_profile.get('id', 'unknown')
                }
            )
            
        except Exception as e:
            self.logger.error(f"Profile analysis failed: {str(e)}")
            return AgentResult(
                success=False,
                error=f"Profile analysis failed: {str(e)}"
            )
    
    def _analyze_lifestyle(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze lifestyle factors from profile"""
        lifestyle = {
            'activity_level': self._determine_activity_level(profile),
            'social_preference': self._determine_social_preference(profile),
            'cleanliness_standard': self._determine_cleanliness_standard(profile),
            'noise_tolerance': self._determine_noise_tolerance(profile),
            'schedule_type': self._determine_schedule_type(profile)
        }
        
        # Calculate lifestyle compatibility score
        lifestyle['compatibility_score'] = self._calculate_lifestyle_score(lifestyle)
        
        return lifestyle
    
    def _analyze_preferences(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze user preferences and requirements"""
        preferences = {
            'budget_preference': self._analyze_budget_preference(profile),
            'location_preference': self._analyze_location_preference(profile),
            'amenity_preferences': self._analyze_amenity_preferences(profile),
            'roommate_preferences': self._analyze_roommate_preferences(profile),
            'deal_breakers': self._identify_deal_breakers(profile)
        }
        
        return preferences
    
    def _extract_compatibility_factors(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key factors that affect compatibility"""
        factors = {
            'primary_factors': [],
            'secondary_factors': [],
            'weighted_factors': {}
        }
        
        # Primary factors (high impact)
        if profile.get('smoking_preference'):
            factors['primary_factors'].append('smoking_preference')
            factors['weighted_factors']['smoking_preference'] = 0.3
        
        if profile.get('sleep_schedule'):
            factors['primary_factors'].append('sleep_schedule')
            factors['weighted_factors']['sleep_schedule'] = 0.25
        
        if profile.get('cleanliness_level'):
            factors['primary_factors'].append('cleanliness_level')
            factors['weighted_factors']['cleanliness_level'] = 0.2
        
        # Secondary factors (medium impact)
        if profile.get('social_level'):
            factors['secondary_factors'].append('social_level')
            factors['weighted_factors']['social_level'] = 0.15
        
        if profile.get('study_habits'):
            factors['secondary_factors'].append('study_habits')
            factors['weighted_factors']['study_habits'] = 0.1
        
        return factors
    
    def _identify_risk_factors(self, profile: Dict[str, Any]) -> List[str]:
        """Identify potential risk factors in profile"""
        risk_factors = []
        
        # Check for potential conflicts
        if profile.get('smoking_preference') == 'smoker':
            risk_factors.append('smoking_conflict_risk')
        
        if profile.get('cleanliness_level') in ['very_messy', 'extremely_messy']:
            risk_factors.append('cleanliness_conflict_risk')
        
        if profile.get('social_level') == 'very_social' and profile.get('study_habits') == 'needs_quiet':
            risk_factors.append('social_vs_study_conflict')
        
        if profile.get('sleep_schedule') == 'night_owl' and profile.get('sleep_schedule') == 'early_bird':
            risk_factors.append('sleep_schedule_conflict')
        
        return risk_factors
    
    def _calculate_compatibility_components(self, profile: Dict[str, Any]) -> Dict[str, float]:
        """Calculate individual compatibility score components"""
        components = {
            'lifestyle_match': 0.0,
            'preference_alignment': 0.0,
            'risk_factor_penalty': 0.0,
            'overall_compatibility': 0.0
        }
        
        # Calculate lifestyle match score
        components['lifestyle_match'] = self._calculate_lifestyle_score(
            self._analyze_lifestyle(profile)
        )
        
        # Calculate preference alignment
        components['preference_alignment'] = self._calculate_preference_alignment(profile)
        
        # Calculate risk factor penalty
        risk_factors = self._identify_risk_factors(profile)
        components['risk_factor_penalty'] = min(len(risk_factors) * 0.1, 0.3)
        
        # Calculate overall compatibility
        components['overall_compatibility'] = (
            components['lifestyle_match'] * 0.4 +
            components['preference_alignment'] * 0.4 +
            (1.0 - components['risk_factor_penalty']) * 0.2
        )
        
        return components
    
    def _generate_recommendation_insights(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights for recommendation system"""
        insights = {
            'ideal_roommate_profile': self._create_ideal_roommate_profile(profile),
            'matching_priorities': self._determine_matching_priorities(profile),
            'flexibility_areas': self._identify_flexibility_areas(profile),
            'non_negotiable_factors': self._identify_non_negotiable_factors(profile)
        }
        
        return insights
    
    # Helper methods for analysis
    def _determine_activity_level(self, profile: Dict[str, Any]) -> str:
        """Determine user's activity level"""
        if profile.get('social_level') == 'very_social':
            return 'high'
        elif profile.get('social_level') == 'moderate':
            return 'medium'
        else:
            return 'low'
    
    def _determine_social_preference(self, profile: Dict[str, Any]) -> str:
        """Determine social preference"""
        return profile.get('social_level', 'moderate')
    
    def _determine_cleanliness_standard(self, profile: Dict[str, Any]) -> str:
        """Determine cleanliness standard"""
        return profile.get('cleanliness_level', 'moderate')
    
    def _determine_noise_tolerance(self, profile: Dict[str, Any]) -> str:
        """Determine noise tolerance"""
        if profile.get('study_habits') == 'needs_quiet':
            return 'low'
        elif profile.get('study_habits') == 'can_handle_some_noise':
            return 'medium'
        else:
            return 'high'
    
    def _determine_schedule_type(self, profile: Dict[str, Any]) -> str:
        """Determine schedule type"""
        return profile.get('sleep_schedule', 'moderate')
    
    def _calculate_lifestyle_score(self, lifestyle: Dict[str, Any]) -> float:
        """Calculate lifestyle compatibility score"""
        # This would be more sophisticated in a real implementation
        base_score = 0.7
        
        # Adjust based on lifestyle factors
        if lifestyle.get('activity_level') == 'medium':
            base_score += 0.1
        elif lifestyle.get('activity_level') == 'low':
            base_score += 0.05
        
        return min(base_score, 1.0)
    
    def _analyze_budget_preference(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze budget preferences"""
        budget = profile.get('budget_PKR', 0)
        return {
            'budget_range': budget,
            'budget_flexibility': 'high' if budget > 50000 else 'low',
            'budget_priority': 'high'
        }
    
    def _analyze_location_preference(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze location preferences"""
        return {
            'preferred_city': profile.get('city', ''),
            'preferred_area': profile.get('area', ''),
            'location_flexibility': 'medium'
        }
    
    def _analyze_amenity_preferences(self, profile: Dict[str, Any]) -> List[str]:
        """Analyze amenity preferences"""
        # This would parse amenity preferences from profile
        return ['wifi', 'parking', 'laundry']
    
    def _analyze_roommate_preferences(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze roommate preferences"""
        return {
            'age_preference': profile.get('age_preference', 'flexible'),
            'gender_preference': profile.get('gender_preference', 'flexible'),
            'occupation_preference': profile.get('occupation_preference', 'flexible')
        }
    
    def _identify_deal_breakers(self, profile: Dict[str, Any]) -> List[str]:
        """Identify deal breakers"""
        deal_breakers = []
        
        if profile.get('smoking_preference') == 'non_smoker':
            deal_breakers.append('smoking')
        
        if profile.get('pet_preference') == 'no_pets':
            deal_breakers.append('pets')
        
        return deal_breakers
    
    def _calculate_preference_alignment(self, profile: Dict[str, Any]) -> float:
        """Calculate preference alignment score"""
        # Simplified calculation
        return 0.8
    
    def _create_ideal_roommate_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Create ideal roommate profile based on user preferences"""
        return {
            'compatible_smoking': 'non_smoker' if profile.get('smoking_preference') == 'non_smoker' else 'flexible',
            'compatible_cleanliness': profile.get('cleanliness_level', 'moderate'),
            'compatible_social_level': profile.get('social_level', 'moderate'),
            'compatible_sleep_schedule': profile.get('sleep_schedule', 'moderate')
        }
    
    def _determine_matching_priorities(self, profile: Dict[str, Any]) -> List[str]:
        """Determine matching priorities"""
        priorities = []
        
        if profile.get('smoking_preference'):
            priorities.append('smoking_compatibility')
        
        if profile.get('cleanliness_level'):
            priorities.append('cleanliness_compatibility')
        
        if profile.get('social_level'):
            priorities.append('social_compatibility')
        
        return priorities
    
    def _identify_flexibility_areas(self, profile: Dict[str, Any]) -> List[str]:
        """Identify areas where user is flexible"""
        flexible_areas = []
        
        if profile.get('budget_PKR', 0) > 50000:
            flexible_areas.append('budget')
        
        if profile.get('area_preference') == 'flexible':
            flexible_areas.append('location')
        
        return flexible_areas
    
    def _identify_non_negotiable_factors(self, profile: Dict[str, Any]) -> List[str]:
        """Identify non-negotiable factors"""
        non_negotiable = []
        
        if profile.get('smoking_preference') == 'non_smoker':
            non_negotiable.append('no_smoking')
        
        if profile.get('pet_preference') == 'no_pets':
            non_negotiable.append('no_pets')
        
        return non_negotiable
