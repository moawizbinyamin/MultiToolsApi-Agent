"""
Match Optimizer Agent - Optimizes roommate matching algorithms
Uses advanced algorithms to find the best matches based on compatibility analysis
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

from ..core.base_agent import BaseAgent, AgentResult, AgentPriority

class MatchOptimizerAgent(BaseAgent):
    """
    Optimizes roommate matching using advanced algorithms
    Considers multiple factors and provides ranked matches
    """
    
    def __init__(self):
        super().__init__(
            name="MatchOptimizer",
            priority=AgentPriority.HIGH,
            max_retries=2,
            timeout=20.0
        )
        self.logger.info("MatchOptimizer Agent initialized")
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate that input contains required matching data"""
        required_fields = ['user_profile', 'potential_matches']
        return all(field in input_data for field in required_fields)
    
    async def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """Optimize roommate matches using advanced algorithms"""
        try:
            user_profile = input_data['user_profile']
            potential_matches = input_data['potential_matches']
            
            # Get profile analysis if available
            profile_analysis = input_data.get('ProfileAnalyzer_compatibility_factors', {})
            
            # Optimize matches
            optimized_matches = self._optimize_matches(user_profile, potential_matches, profile_analysis)
            
            # Calculate detailed compatibility scores
            scored_matches = self._calculate_detailed_scores(user_profile, optimized_matches)
            
            # Rank matches by overall compatibility
            ranked_matches = self._rank_matches(scored_matches)
            
            # Generate match insights
            match_insights = self._generate_match_insights(user_profile, ranked_matches)
            
            optimization_result = {
                'optimized_matches': ranked_matches,
                'match_insights': match_insights,
                'optimization_metrics': self._calculate_optimization_metrics(ranked_matches),
                'recommendation_summary': self._generate_recommendation_summary(ranked_matches)
            }
            
            return AgentResult(
                success=True,
                data=optimization_result,
                metadata={
                    'optimization_timestamp': datetime.now().isoformat(),
                    'total_matches_processed': len(potential_matches),
                    'optimized_matches_count': len(ranked_matches)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Match optimization failed: {str(e)}")
            return AgentResult(
                success=False,
                error=f"Match optimization failed: {str(e)}"
            )
    
    def _optimize_matches(self, 
                         user_profile: Dict[str, Any], 
                         potential_matches: List[Dict[str, Any]],
                         profile_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Optimize matches using multi-factor analysis"""
        optimized_matches = []
        
        for match in potential_matches:
            # Calculate compatibility score
            compatibility_score = self._calculate_compatibility_score(user_profile, match, profile_analysis)
            
            # Calculate match quality factors
            quality_factors = self._calculate_quality_factors(user_profile, match)
            
            # Create optimized match object
            optimized_match = {
                'profile': match,
                'compatibility_score': compatibility_score,
                'quality_factors': quality_factors,
                'match_strengths': self._identify_match_strengths(user_profile, match),
                'potential_conflicts': self._identify_potential_conflicts(user_profile, match),
                'optimization_notes': self._generate_optimization_notes(user_profile, match)
            }
            
            optimized_matches.append(optimized_match)
        
        return optimized_matches
    
    def _calculate_compatibility_score(self, 
                                     user_profile: Dict[str, Any], 
                                     match_profile: Dict[str, Any],
                                     profile_analysis: Dict[str, Any]) -> float:
        """Calculate detailed compatibility score"""
        # Get weighted factors from profile analysis
        weighted_factors = profile_analysis.get('weighted_factors', {})
        
        # Calculate individual factor scores
        factor_scores = {}
        
        # Smoking compatibility (high weight)
        if 'smoking_preference' in weighted_factors:
            smoking_score = self._calculate_smoking_compatibility(
                user_profile.get('smoking_preference'),
                match_profile.get('smoking_preference')
            )
            factor_scores['smoking'] = smoking_score * weighted_factors['smoking_preference']
        
        # Sleep schedule compatibility
        if 'sleep_schedule' in weighted_factors:
            sleep_score = self._calculate_sleep_compatibility(
                user_profile.get('sleep_schedule'),
                match_profile.get('sleep_schedule')
            )
            factor_scores['sleep'] = sleep_score * weighted_factors['sleep_schedule']
        
        # Cleanliness compatibility
        if 'cleanliness_level' in weighted_factors:
            cleanliness_score = self._calculate_cleanliness_compatibility(
                user_profile.get('cleanliness_level'),
                match_profile.get('cleanliness_level')
            )
            factor_scores['cleanliness'] = cleanliness_score * weighted_factors['cleanliness_level']
        
        # Social level compatibility
        if 'social_level' in weighted_factors:
            social_score = self._calculate_social_compatibility(
                user_profile.get('social_level'),
                match_profile.get('social_level')
            )
            factor_scores['social'] = social_score * weighted_factors['social_level']
        
        # Study habits compatibility
        if 'study_habits' in weighted_factors:
            study_score = self._calculate_study_compatibility(
                user_profile.get('study_habits'),
                match_profile.get('study_habits')
            )
            factor_scores['study'] = study_score * weighted_factors['study_habits']
        
        # Calculate overall compatibility score
        total_score = sum(factor_scores.values())
        max_possible_score = sum(weighted_factors.values())
        
        compatibility_score = total_score / max_possible_score if max_possible_score > 0 else 0.0
        
        return min(compatibility_score, 1.0)
    
    def _calculate_quality_factors(self, 
                                 user_profile: Dict[str, Any], 
                                 match_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate additional quality factors"""
        quality_factors = {
            'budget_compatibility': self._calculate_budget_compatibility(user_profile, match_profile),
            'location_compatibility': self._calculate_location_compatibility(user_profile, match_profile),
            'lifestyle_alignment': self._calculate_lifestyle_alignment(user_profile, match_profile),
            'communication_style': self._assess_communication_style(match_profile),
            'reliability_score': self._assess_reliability(match_profile)
        }
        
        return quality_factors
    
    def _identify_match_strengths(self, 
                                user_profile: Dict[str, Any], 
                                match_profile: Dict[str, Any]) -> List[str]:
        """Identify key strengths of this match"""
        strengths = []
        
        # Check for strong compatibility in key areas
        if self._calculate_smoking_compatibility(
            user_profile.get('smoking_preference'),
            match_profile.get('smoking_preference')
        ) >= 0.9:
            strengths.append('smoking_compatibility')
        
        if self._calculate_sleep_compatibility(
            user_profile.get('sleep_schedule'),
            match_profile.get('sleep_schedule')
        ) >= 0.8:
            strengths.append('sleep_schedule_compatibility')
        
        if self._calculate_cleanliness_compatibility(
            user_profile.get('cleanliness_level'),
            match_profile.get('cleanliness_level')
        ) >= 0.8:
            strengths.append('cleanliness_compatibility')
        
        if self._calculate_budget_compatibility(user_profile, match_profile) >= 0.8:
            strengths.append('budget_compatibility')
        
        return strengths
    
    def _identify_potential_conflicts(self, 
                                    user_profile: Dict[str, Any], 
                                    match_profile: Dict[str, Any]) -> List[str]:
        """Identify potential conflicts"""
        conflicts = []
        
        # Check for major incompatibilities
        if self._calculate_smoking_compatibility(
            user_profile.get('smoking_preference'),
            match_profile.get('smoking_preference')
        ) < 0.3:
            conflicts.append('smoking_conflict')
        
        if self._calculate_sleep_compatibility(
            user_profile.get('sleep_schedule'),
            match_profile.get('sleep_schedule')
        ) < 0.3:
            conflicts.append('sleep_schedule_conflict')
        
        if self._calculate_social_compatibility(
            user_profile.get('social_level'),
            match_profile.get('social_level')
        ) < 0.3:
            conflicts.append('social_level_conflict')
        
        return conflicts
    
    def _generate_optimization_notes(self, 
                                   user_profile: Dict[str, Any], 
                                   match_profile: Dict[str, Any]) -> str:
        """Generate optimization notes for this match"""
        notes = []
        
        # Add notes based on compatibility analysis
        smoking_comp = self._calculate_smoking_compatibility(
            user_profile.get('smoking_preference'),
            match_profile.get('smoking_preference')
        )
        
        if smoking_comp >= 0.9:
            notes.append("Excellent smoking compatibility")
        elif smoking_comp < 0.3:
            notes.append("Potential smoking conflict")
        
        budget_comp = self._calculate_budget_compatibility(user_profile, match_profile)
        if budget_comp >= 0.8:
            notes.append("Strong budget alignment")
        
        return "; ".join(notes) if notes else "Standard compatibility"
    
    def _calculate_detailed_scores(self, 
                                 user_profile: Dict[str, Any], 
                                 optimized_matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate detailed scores for each match"""
        for match in optimized_matches:
            # Add detailed scoring breakdown
            match['detailed_scores'] = {
                'overall_compatibility': match['compatibility_score'],
                'lifestyle_match': self._calculate_lifestyle_alignment(user_profile, match['profile']),
                'budget_match': match['quality_factors']['budget_compatibility'],
                'location_match': match['quality_factors']['location_compatibility'],
                'communication_match': match['quality_factors']['communication_style'],
                'reliability_match': match['quality_factors']['reliability_score']
            }
            
            # Calculate weighted final score
            match['final_score'] = self._calculate_weighted_final_score(match['detailed_scores'])
        
        return optimized_matches
    
    def _rank_matches(self, scored_matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank matches by final score"""
        return sorted(scored_matches, key=lambda x: x['final_score'], reverse=True)
    
    def _generate_match_insights(self, 
                               user_profile: Dict[str, Any], 
                               ranked_matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate insights about the matching results"""
        if not ranked_matches:
            return {'insights': 'No matches found'}
        
        top_match = ranked_matches[0]
        
        insights = {
            'top_match_analysis': {
                'compatibility_score': top_match['final_score'],
                'key_strengths': top_match['match_strengths'],
                'potential_conflicts': top_match['potential_conflicts'],
                'recommendation_confidence': self._calculate_recommendation_confidence(top_match)
            },
            'overall_matching_quality': self._assess_overall_matching_quality(ranked_matches),
            'recommendation_strategy': self._determine_recommendation_strategy(ranked_matches)
        }
        
        return insights
    
    def _calculate_optimization_metrics(self, ranked_matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate optimization metrics"""
        if not ranked_matches:
            return {}
        
        scores = [match['final_score'] for match in ranked_matches]
        
        return {
            'average_compatibility': sum(scores) / len(scores),
            'max_compatibility': max(scores),
            'min_compatibility': min(scores),
            'score_distribution': self._calculate_score_distribution(scores),
            'high_quality_matches': len([s for s in scores if s >= 0.8]),
            'medium_quality_matches': len([s for s in scores if 0.6 <= s < 0.8]),
            'low_quality_matches': len([s for s in scores if s < 0.6])
        }
    
    def _generate_recommendation_summary(self, ranked_matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate recommendation summary"""
        if not ranked_matches:
            return {'summary': 'No suitable matches found'}
        
        top_3 = ranked_matches[:3]
        
        return {
            'total_matches': len(ranked_matches),
            'recommended_matches': len(top_3),
            'top_match_score': top_3[0]['final_score'] if top_3 else 0,
            'recommendation_confidence': self._calculate_overall_confidence(top_3),
            'next_steps': self._generate_next_steps(top_3)
        }
    
    # Compatibility calculation methods
    def _calculate_smoking_compatibility(self, user_smoking: str, match_smoking: str) -> float:
        """Calculate smoking compatibility score"""
        if not user_smoking or not match_smoking:
            return 0.5
        
        if user_smoking == match_smoking:
            return 1.0
        elif user_smoking == 'non_smoker' and match_smoking == 'smoker':
            return 0.0
        elif user_smoking == 'smoker' and match_smoking == 'non_smoker':
            return 0.0
        else:
            return 0.7  # Flexible cases
    
    def _calculate_sleep_compatibility(self, user_sleep: str, match_sleep: str) -> float:
        """Calculate sleep schedule compatibility"""
        if not user_sleep or not match_sleep:
            return 0.5
        
        if user_sleep == match_sleep:
            return 1.0
        elif (user_sleep == 'early_bird' and match_sleep == 'night_owl') or \
             (user_sleep == 'night_owl' and match_sleep == 'early_bird'):
            return 0.3
        else:
            return 0.7
    
    def _calculate_cleanliness_compatibility(self, user_clean: str, match_clean: str) -> float:
        """Calculate cleanliness compatibility"""
        if not user_clean or not match_clean:
            return 0.5
        
        if user_clean == match_clean:
            return 1.0
        
        # Map cleanliness levels to numbers for comparison
        clean_levels = {'very_messy': 1, 'messy': 2, 'moderate': 3, 'clean': 4, 'very_clean': 5}
        user_level = clean_levels.get(user_clean, 3)
        match_level = clean_levels.get(match_clean, 3)
        
        # Calculate compatibility based on level difference
        level_diff = abs(user_level - match_level)
        return max(0.0, 1.0 - (level_diff * 0.2))
    
    def _calculate_social_compatibility(self, user_social: str, match_social: str) -> float:
        """Calculate social level compatibility"""
        if not user_social or not match_social:
            return 0.5
        
        if user_social == match_social:
            return 1.0
        
        # Map social levels to numbers
        social_levels = {'very_social': 1, 'social': 2, 'moderate': 3, 'introverted': 4, 'very_introverted': 5}
        user_level = social_levels.get(user_social, 3)
        match_level = social_levels.get(match_social, 3)
        
        level_diff = abs(user_level - match_level)
        return max(0.0, 1.0 - (level_diff * 0.15))
    
    def _calculate_study_compatibility(self, user_study: str, match_study: str) -> float:
        """Calculate study habits compatibility"""
        if not user_study or not match_study:
            return 0.5
        
        if user_study == match_study:
            return 1.0
        elif (user_study == 'needs_quiet' and match_study == 'can_handle_noise') or \
             (user_study == 'can_handle_noise' and match_study == 'needs_quiet'):
            return 0.4
        else:
            return 0.7
    
    def _calculate_budget_compatibility(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any]) -> float:
        """Calculate budget compatibility"""
        user_budget = user_profile.get('budget_PKR', 0)
        match_budget = match_profile.get('budget_PKR', 0)
        
        if not user_budget or not match_budget:
            return 0.5
        
        budget_ratio = min(user_budget, match_budget) / max(user_budget, match_budget)
        return budget_ratio
    
    def _calculate_location_compatibility(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any]) -> float:
        """Calculate location compatibility"""
        user_city = user_profile.get('city', '').lower()
        match_city = match_profile.get('city', '').lower()
        
        if user_city == match_city:
            return 1.0
        else:
            return 0.0
    
    def _calculate_lifestyle_alignment(self, user_profile: Dict[str, Any], match_profile: Dict[str, Any]) -> float:
        """Calculate overall lifestyle alignment"""
        factors = [
            self._calculate_smoking_compatibility(
                user_profile.get('smoking_preference'),
                match_profile.get('smoking_preference')
            ),
            self._calculate_sleep_compatibility(
                user_profile.get('sleep_schedule'),
                match_profile.get('sleep_schedule')
            ),
            self._calculate_cleanliness_compatibility(
                user_profile.get('cleanliness_level'),
                match_profile.get('cleanliness_level')
            ),
            self._calculate_social_compatibility(
                user_profile.get('social_level'),
                match_profile.get('social_level')
            )
        ]
        
        return sum(factors) / len(factors)
    
    def _assess_communication_style(self, match_profile: Dict[str, Any]) -> float:
        """Assess communication style compatibility"""
        # This would be based on profile data about communication preferences
        return 0.8  # Placeholder
    
    def _assess_reliability(self, match_profile: Dict[str, Any]) -> float:
        """Assess reliability score"""
        # This would be based on profile completeness and other factors
        return 0.8  # Placeholder
    
    def _calculate_weighted_final_score(self, detailed_scores: Dict[str, float]) -> float:
        """Calculate weighted final score"""
        weights = {
            'overall_compatibility': 0.3,
            'lifestyle_match': 0.25,
            'budget_match': 0.2,
            'location_match': 0.15,
            'communication_match': 0.05,
            'reliability_match': 0.05
        }
        
        weighted_score = sum(
            detailed_scores.get(factor, 0) * weight
            for factor, weight in weights.items()
        )
        
        return min(weighted_score, 1.0)
    
    def _calculate_recommendation_confidence(self, match: Dict[str, Any]) -> float:
        """Calculate confidence in this recommendation"""
        score = match['final_score']
        conflicts = len(match['potential_conflicts'])
        strengths = len(match['match_strengths'])
        
        confidence = score * 0.7 + (strengths * 0.1) - (conflicts * 0.1)
        return max(0.0, min(confidence, 1.0))
    
    def _assess_overall_matching_quality(self, ranked_matches: List[Dict[str, Any]]) -> str:
        """Assess overall quality of matching results"""
        if not ranked_matches:
            return 'poor'
        
        avg_score = sum(match['final_score'] for match in ranked_matches) / len(ranked_matches)
        
        if avg_score >= 0.8:
            return 'excellent'
        elif avg_score >= 0.6:
            return 'good'
        elif avg_score >= 0.4:
            return 'fair'
        else:
            return 'poor'
    
    def _determine_recommendation_strategy(self, ranked_matches: List[Dict[str, Any]]) -> str:
        """Determine recommendation strategy based on match quality"""
        if not ranked_matches:
            return 'expand_search'
        
        top_score = ranked_matches[0]['final_score']
        
        if top_score >= 0.9:
            return 'high_confidence'
        elif top_score >= 0.7:
            return 'moderate_confidence'
        elif top_score >= 0.5:
            return 'cautious_recommendation'
        else:
            return 'expand_search'
    
    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """Calculate score distribution"""
        return {
            'excellent': len([s for s in scores if s >= 0.9]),
            'good': len([s for s in scores if 0.7 <= s < 0.9]),
            'fair': len([s for s in scores if 0.5 <= s < 0.7]),
            'poor': len([s for s in scores if s < 0.5])
        }
    
    def _calculate_overall_confidence(self, top_matches: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence in recommendations"""
        if not top_matches:
            return 0.0
        
        confidences = [self._calculate_recommendation_confidence(match) for match in top_matches]
        return sum(confidences) / len(confidences)
    
    def _generate_next_steps(self, top_matches: List[Dict[str, Any]]) -> List[str]:
        """Generate next steps for user"""
        steps = []
        
        if top_matches:
            steps.append("Review top matches and their compatibility details")
            steps.append("Contact potential roommates through the platform")
            steps.append("Schedule meetups to verify compatibility")
        
        if len(top_matches) < 3:
            steps.append("Consider expanding search criteria")
        
        return steps
