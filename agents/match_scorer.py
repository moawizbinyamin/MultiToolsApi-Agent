from typing import Dict, Any, List, Tuple
import random
from dataclasses import dataclass

@dataclass
class CompatibilityScore:
    """Data class for compatibility scoring"""
    overall_score: float
    sleep_compatibility: float
    cleanliness_compatibility: float
    noise_compatibility: float
    study_compatibility: float
    budget_compatibility: float
    location_compatibility: float
    lifestyle_compatibility: float

@dataclass
class MatchResult:
    """Data class for match results"""
    profile: Dict[str, Any]
    compatibility_score: CompatibilityScore
    match_reasons: List[str]
    potential_issues: List[str]

class MatchScorerAgent:
    """
    Rule-based agent for scoring roommate compatibility
    Provides diverse and relevant matches based on user preferences
    """
    
    def __init__(self):
        # Compatibility weights (sum to 1.0)
        self.weights = {
            'sleep': 0.20,
            'cleanliness': 0.15,
            'noise': 0.15,
            'study': 0.15,
            'budget': 0.20,
            'location': 0.10,
            'lifestyle': 0.05
        }
        
        # Scoring rules for different preferences
        self.scoring_rules = {
            'sleep_schedule': {
                'perfect_match': 1.0,    # Same schedule
                'good_match': 0.7,       # Compatible schedules
                'neutral_match': 0.4,    # Different but not conflicting
                'poor_match': 0.1        # Conflicting schedules
            },
            'cleanliness': {
                'perfect_match': 1.0,    # Same level
                'good_match': 0.8,       # Tidy + Average
                'neutral_match': 0.5,    # Average + Average
                'poor_match': 0.2        # Tidy + Messy
            },
            'noise_tolerance': {
                'perfect_match': 1.0,    # Same tolerance
                'good_match': 0.8,       # Moderate + Quiet/Loud ok
                'neutral_match': 0.6,    # Different but manageable
                'poor_match': 0.3        # Quiet + Loud ok
            },
            'study_habits': {
                'perfect_match': 1.0,    # Same habits
                'good_match': 0.8,       # Compatible habits
                'neutral_match': 0.5,    # Different but not conflicting
                'poor_match': 0.2        # Conflicting habits
            }
        }
        
        # Compatibility matrices
        self.sleep_compatibility = {
            'Early riser': {'Early riser': 'perfect_match', 'Flexible': 'good_match', 'Night owl': 'poor_match'},
            'Night owl': {'Night owl': 'perfect_match', 'Flexible': 'good_match', 'Early riser': 'poor_match'},
            'Flexible': {'Flexible': 'perfect_match', 'Early riser': 'good_match', 'Night owl': 'good_match'}
        }
        
        self.cleanliness_compatibility = {
            'Tidy': {'Tidy': 'perfect_match', 'Average': 'good_match', 'Messy': 'poor_match'},
            'Average': {'Average': 'perfect_match', 'Tidy': 'good_match', 'Messy': 'neutral_match'},
            'Messy': {'Messy': 'perfect_match', 'Average': 'neutral_match', 'Tidy': 'poor_match'}
        }
        
        self.noise_compatibility = {
            'Quiet': {'Quiet': 'perfect_match', 'Moderate': 'good_match', 'Loud ok': 'poor_match'},
            'Moderate': {'Moderate': 'perfect_match', 'Quiet': 'good_match', 'Loud ok': 'good_match'},
            'Loud ok': {'Loud ok': 'perfect_match', 'Moderate': 'good_match', 'Quiet': 'poor_match'}
        }
        
        self.study_compatibility = {
            'Library': {'Library': 'perfect_match', 'Room study': 'good_match', 'Online classes': 'neutral_match', 'Late-night study': 'poor_match'},
            'Room study': {'Room study': 'perfect_match', 'Library': 'good_match', 'Online classes': 'good_match', 'Late-night study': 'neutral_match'},
            'Online classes': {'Online classes': 'perfect_match', 'Room study': 'good_match', 'Library': 'neutral_match', 'Late-night study': 'good_match'},
            'Late-night study': {'Late-night study': 'perfect_match', 'Online classes': 'good_match', 'Room study': 'neutral_match', 'Library': 'poor_match'}
        }

    def calculate_compatibility_score(self, user_profile: Dict[str, Any], potential_match: Dict[str, Any]) -> CompatibilityScore:
        """
        Calculate detailed compatibility score between two profiles
        """
        
        # Sleep schedule compatibility
        sleep_score = self._calculate_sleep_compatibility(
            user_profile.get('sleep_schedule', ''),
            potential_match.get('sleep_schedule', '')
        )
        
        # Cleanliness compatibility
        cleanliness_score = self._calculate_cleanliness_compatibility(
            user_profile.get('cleanliness', ''),
            potential_match.get('cleanliness', '')
        )
        
        # Noise tolerance compatibility
        noise_score = self._calculate_noise_compatibility(
            user_profile.get('noise_tolerance', ''),
            potential_match.get('noise_tolerance', '')
        )
        
        # Study habits compatibility
        study_score = self._calculate_study_compatibility(
            user_profile.get('study_habits', ''),
            potential_match.get('study_habits', '')
        )
        
        # Budget compatibility
        budget_score = self._calculate_budget_compatibility(
            user_profile.get('budget_pkr', 0),
            potential_match.get('budget_pkr', 0)
        )
        
        # Location compatibility
        location_score = self._calculate_location_compatibility(
            user_profile.get('city', ''),
            potential_match.get('city', ''),
            user_profile.get('area', ''),
            potential_match.get('area', '')
        )
        
        # Lifestyle compatibility (food preferences, etc.)
        lifestyle_score = self._calculate_lifestyle_compatibility(
            user_profile.get('food_pref', ''),
            potential_match.get('food_pref', '')
        )
        
        # Calculate weighted overall score
        overall_score = (
            sleep_score * self.weights['sleep'] +
            cleanliness_score * self.weights['cleanliness'] +
            noise_score * self.weights['noise'] +
            study_score * self.weights['study'] +
            budget_score * self.weights['budget'] +
            location_score * self.weights['location'] +
            lifestyle_score * self.weights['lifestyle']
        )
        
        return CompatibilityScore(
            overall_score=overall_score,
            sleep_compatibility=sleep_score,
            cleanliness_compatibility=cleanliness_score,
            noise_compatibility=noise_score,
            study_compatibility=study_score,
            budget_compatibility=budget_score,
            location_compatibility=location_score,
            lifestyle_compatibility=lifestyle_score
        )

    def _calculate_sleep_compatibility(self, user_sleep: str, match_sleep: str) -> float:
        """Calculate sleep schedule compatibility"""
        if not user_sleep or not match_sleep:
            return 0.5  # Neutral if missing data
            
        compatibility_type = self.sleep_compatibility.get(user_sleep, {}).get(match_sleep, 'neutral_match')
        return self.scoring_rules['sleep_schedule'][compatibility_type]

    def _calculate_cleanliness_compatibility(self, user_cleanliness: str, match_cleanliness: str) -> float:
        """Calculate cleanliness compatibility"""
        if not user_cleanliness or not match_cleanliness:
            return 0.5
            
        compatibility_type = self.cleanliness_compatibility.get(user_cleanliness, {}).get(match_cleanliness, 'neutral_match')
        return self.scoring_rules['cleanliness'][compatibility_type]

    def _calculate_noise_compatibility(self, user_noise: str, match_noise: str) -> float:
        """Calculate noise tolerance compatibility"""
        if not user_noise or not match_noise:
            return 0.5
            
        compatibility_type = self.noise_compatibility.get(user_noise, {}).get(match_noise, 'neutral_match')
        return self.scoring_rules['noise_tolerance'][compatibility_type]

    def _calculate_study_compatibility(self, user_study: str, match_study: str) -> float:
        """Calculate study habits compatibility"""
        if not user_study or not match_study:
            return 0.5
            
        compatibility_type = self.study_compatibility.get(user_study, {}).get(match_study, 'neutral_match')
        return self.scoring_rules['study_habits'][compatibility_type]

    def _calculate_budget_compatibility(self, user_budget: int, match_budget: int) -> float:
        """Calculate budget compatibility"""
        if user_budget <= 0 or match_budget <= 0:
            return 0.5
            
        # Calculate budget difference percentage
        budget_diff = abs(user_budget - match_budget)
        avg_budget = (user_budget + match_budget) / 2
        diff_percentage = budget_diff / avg_budget if avg_budget > 0 else 1
        
        # Score based on budget difference
        if diff_percentage <= 0.1:  # Within 10%
            return 1.0
        elif diff_percentage <= 0.2:  # Within 20%
            return 0.8
        elif diff_percentage <= 0.3:  # Within 30%
            return 0.6
        elif diff_percentage <= 0.5:  # Within 50%
            return 0.4
        else:
            return 0.2

    def _calculate_location_compatibility(self, user_city: str, match_city: str, user_area: str, match_area: str) -> float:
        """Calculate location compatibility"""
        if not user_city or not match_city:
            return 0.5
            
        # Same city and area
        if user_city.lower() == match_city.lower() and user_area.lower() == match_area.lower():
            return 1.0
        # Same city, different area
        elif user_city.lower() == match_city.lower():
            return 0.8
        # Different cities
        else:
            return 0.3

    def _calculate_lifestyle_compatibility(self, user_food: str, match_food: str) -> float:
        """Calculate lifestyle compatibility"""
        if not user_food or not match_food:
            return 0.5
            
        # Flexible matches with anyone
        if user_food == 'Flexible' or match_food == 'Flexible':
            return 0.8
        # Same preference
        elif user_food == match_food:
            return 1.0
        # Different preferences (Veg vs Non-veg)
        else:
            return 0.4

    def generate_match_reasons(self, user_profile: Dict[str, Any], potential_match: Dict[str, Any], score: CompatibilityScore) -> List[str]:
        """Generate reasons why this is a good match"""
        reasons = []
        
        # High compatibility areas
        if score.sleep_compatibility >= 0.8:
            reasons.append(f"Both have {potential_match.get('sleep_schedule', 'compatible')} sleep schedules")
        
        if score.cleanliness_compatibility >= 0.8:
            reasons.append(f"Similar cleanliness standards ({potential_match.get('cleanliness', 'compatible')})")
        
        if score.noise_compatibility >= 0.8:
            reasons.append(f"Compatible noise tolerance ({potential_match.get('noise_tolerance', 'compatible')})")
        
        if score.study_compatibility >= 0.8:
            reasons.append(f"Similar study habits ({potential_match.get('study_habits', 'compatible')})")
        
        if score.budget_compatibility >= 0.8:
            reasons.append(f"Budget aligned (PKR {potential_match.get('budget_pkr', 0)})")
        
        if score.location_compatibility >= 0.8:
            reasons.append(f"Same location ({potential_match.get('city', '')}, {potential_match.get('area', '')})")
        
        # Add diversity reasons
        if score.lifestyle_compatibility >= 0.7:
            food_pref = potential_match.get('food_pref', '')
            if food_pref:
                reasons.append(f"Food preference: {food_pref}")
        
        return reasons

    def generate_potential_issues(self, user_profile: Dict[str, Any], potential_match: Dict[str, Any], score: CompatibilityScore) -> List[str]:
        """Generate potential issues with this match"""
        issues = []
        
        # Low compatibility areas
        if score.sleep_compatibility <= 0.3:
            issues.append(f"Different sleep schedules may cause conflicts")
        
        if score.cleanliness_compatibility <= 0.3:
            issues.append(f"Different cleanliness standards may cause issues")
        
        if score.noise_compatibility <= 0.3:
            issues.append(f"Different noise tolerance levels may cause conflicts")
        
        if score.study_compatibility <= 0.3:
            issues.append(f"Different study habits may interfere with each other")
        
        if score.budget_compatibility <= 0.3:
            issues.append(f"Significant budget difference may cause financial stress")
        
        if score.location_compatibility <= 0.3:
            issues.append(f"Different locations may not be convenient")
        
        return issues

    def find_matches(self, user_profile: Dict[str, Any], filtered_profiles: List[Dict[str, Any]], top_n: int = 10) -> List[MatchResult]:
        """
        Find top N compatible matches for a user from pre-filtered profiles
        This assumes the profiles are already filtered by city and compatible roles
        """
        user_id = user_profile.get('user_id', '')
        
        # Filter out self from the already filtered profiles
        potential_matches = []
        for profile in filtered_profiles:
            # Skip self
            if profile.get('user_id') == user_id:
                continue
            potential_matches.append(profile)
        
        if not potential_matches:
            return []
        
        # Calculate compatibility scores
        match_results = []
        for profile in potential_matches:
            score = self.calculate_compatibility_score(user_profile, profile)
            reasons = self.generate_match_reasons(user_profile, profile, score)
            issues = self.generate_potential_issues(user_profile, profile, score)
            
            match_results.append(MatchResult(
                profile=profile,
                compatibility_score=score,
                match_reasons=reasons,
                potential_issues=issues
            ))
        
        # Sort by overall compatibility score (descending)
        match_results.sort(key=lambda x: x.compatibility_score.overall_score, reverse=True)
        
        # Add diversity to top matches
        diverse_matches = self._add_diversity(match_results, top_n)
        
        return diverse_matches

    def get_compatible_roles(self, user_role: str) -> List[str]:
        """
        Get list of roles that are compatible with the user's role
        """
        if user_role == 'provider':
            return ['seeker']  # Providers can match with seekers
        elif user_role == 'seeker':
            return ['provider', 'seeker']  # Seekers can match with both providers and seekers
        else:
            return ['provider', 'seeker']  # Default: allow all matches

    def _are_roles_compatible(self, user_role: str, match_role: str) -> bool:
        """
        Check if roles are compatible (provider can only match with seeker)
        """
        if not user_role or not match_role:
            return True  # Allow if role is not specified
            
        # Provider can only match with seeker and vice versa
        return (user_role == 'provider' and match_role == 'seeker') or \
               (user_role == 'seeker' and match_role == 'provider')

    def _add_diversity(self, match_results: List[MatchResult], top_n: int) -> List[MatchResult]:
        """
        Add diversity to top matches to avoid showing only similar profiles
        """
        if len(match_results) <= top_n:
            return match_results
        
        # Take top matches but ensure some diversity
        diverse_matches = []
        used_cities = set()
        used_areas = set()
        
        # First pass: add high-scoring matches with diversity
        for match in match_results:
            if len(diverse_matches) >= top_n:
                break
                
            profile = match.profile
            city = profile.get('city', '').lower()
            area = profile.get('area', '').lower()
            
            # Add if we haven't seen this city/area combination recently
            location_key = f"{city}_{area}"
            if location_key not in used_cities and len(diverse_matches) < top_n * 0.6:
                diverse_matches.append(match)
                used_cities.add(location_key)
            elif len(diverse_matches) < top_n:
                diverse_matches.append(match)
        
        # If we still need more matches, add the highest remaining scores
        if len(diverse_matches) < top_n:
            for match in match_results:
                if match not in diverse_matches and len(diverse_matches) < top_n:
                    diverse_matches.append(match)
        
        return diverse_matches[:top_n]

    async def get_top_matches(self, user_id: str, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get top N matches for a user (main interface method)
        """
        try:
            # Get user profile
            user_profile = None
            all_profiles = []
            
            # This would typically come from database
            # For now, we'll use placeholder data
            # In real implementation, fetch from Supabase
            
            if not user_profile:
                return []
            
            # Find matches
            match_results = self.find_matches(user_profile, all_profiles, top_n)
            
            # Convert to API format
            formatted_matches = []
            for result in match_results:
                formatted_match = {
                    'profile': result.profile,
                    'compatibility_score': result.compatibility_score.overall_score,
                    'detailed_scores': {
                        'sleep': result.compatibility_score.sleep_compatibility,
                        'cleanliness': result.compatibility_score.cleanliness_compatibility,
                        'noise': result.compatibility_score.noise_compatibility,
                        'study': result.compatibility_score.study_compatibility,
                        'budget': result.compatibility_score.budget_compatibility,
                        'location': result.compatibility_score.location_compatibility,
                        'lifestyle': result.compatibility_score.lifestyle_compatibility
                    },
                    'match_reasons': result.match_reasons,
                    'potential_issues': result.potential_issues
                }
                formatted_matches.append(formatted_match)
            
            return formatted_matches
            
        except Exception as e:
            print(f"Error in get_top_matches: {e}")
            return []
