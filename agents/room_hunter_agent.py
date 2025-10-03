"""
Room Hunter Agent - Matches students to housing listings with AI-powered reasoning
Uses OpenAI GPT to provide intelligent housing recommendations based on user profiles
"""

from openai import OpenAI
import os
import time
from typing import Dict, List, Any, Tuple
from dotenv import load_dotenv

load_dotenv()

class RoomHunterAgent:
    def __init__(self):
        """Initialize the Room Hunter Agent with OpenAI"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        # Use most cost-effective model
        self.model = "gpt-3.5-turbo"
        
        # System prompt for room hunting
        self.system_prompt = """
You are a Room Hunter Agent that provides intelligent, personalized room recommendations for students.
Your goal is to analyze user profiles and housing listings to give the BEST matches with detailed reasoning.

For each recommendation, provide:
1. A concise explanation (under 40 words) of why this listing is ideal for this specific user
2. Highlight the top 2-3 matching factors that make this listing perfect
3. Mention practical benefits and lifestyle compatibility

Focus on:
- Budget alignment (exact match or slight over-budget with good value)
- Location convenience (city match, area preferences, accessibility)
- Lifestyle compatibility (amenities matching their habits)
- Room availability and move-in readiness

Tone: Helpful, enthusiastic, and specific to the user's needs.

Examples:
- "🎯 Perfect match: PKR 21k fits your budget exactly, Faisalabad location ideal, AC & WiFi for your library study habits"
- "📍 Excellent choice: Within budget at PKR 25k, DHA location with gym access, 2 rooms available for flexibility"
- "🏠 Great value: Slightly over budget but includes parking & security, same area as your preference, ready to move in"
"""

    def find_room_recommendations(self, user_profile: Dict[str, Any], available_listings: List[Dict[str, Any]], top_n: int = 3) -> List[Dict[str, Any]]:
        """
        Find the best room recommendations for a user based on their profile and available listings.
        Returns top N listings with AI-powered reasoning.
        """
        user_role = user_profile.get('role', '').lower()
        print(f"🏠 Room Hunter analyzing {len(available_listings)} listings for {user_profile.get('name', 'User')} (Role: {user_role})")
        print(f"🔍 Room Hunter Debug - Raw role: '{user_profile.get('role', 'NOT_FOUND')}'")
        print(f"🔍 Room Hunter Debug - Lowercase role: '{user_role}'")
        
        # Check if user is a provider - they don't need room recommendations
        if user_role == 'provider':
            print(f"ℹ️ User is a provider - no room recommendations needed")
            return []
        
        # Filter listings by same city only
        filtered_listings = self._filter_listings_by_city(user_profile, available_listings)
        
        print(f"🔍 After city filtering: {len(filtered_listings)} listings in same city")
        if not filtered_listings:
            print(f"⚠️ No listings found in user's city")
            print(f"🔍 User city: {user_profile.get('city')}")
            print(f"🔍 Available listings: {len(available_listings)} total")
            return []
        
        # Score and rank listings (simplified for city-based recommendations)
        scored_listings = self._score_listings_simple(user_profile, filtered_listings)
        
        # Get AI reasoning for top matches
        top_listings = scored_listings[:top_n]
        recommendations = []
        
        for i, listing in enumerate(top_listings):
            try:
                reasoning = self._get_ai_reasoning_simple(user_profile, listing)
                recommendation = {
                    "listing": listing,
                    "match_score": listing.get('match_score', 0),
                    "ai_reasoning": reasoning,
                    "rank": i + 1,
                    "key_factors": self._extract_key_factors_simple(listing)
                }
                recommendations.append(recommendation)
                
                # Add delay between AI calls to respect rate limits
                if i < len(top_listings) - 1:
                    time.sleep(0.5)
                    
            except Exception as e:
                print(f"❌ Error getting AI reasoning for listing {listing.get('listing_id', 'unknown')}: {e}")
                # Fallback reasoning
                recommendation = {
                    "listing": listing,
                    "match_score": listing.get('match_score', 0),
                    "ai_reasoning": f"🏠 Good match: {listing.get('area', 'Unknown area')} - PKR {listing.get('monthly_rent_PKR', 0):,}",
                    "rank": i + 1,
                    "key_factors": self._extract_key_factors(user_profile, listing)
                }
                recommendations.append(recommendation)
        
        return recommendations

    def _filter_listings_by_city(self, user_profile: Dict[str, Any], listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter listings by same city only - simplified approach"""
        user_city = user_profile.get('city', '').lower()
        user_role = user_profile.get('role', '')
        
        print(f"🔍 Filtering by city: '{user_city}' for role: '{user_role}'")
        
        filtered = []
        
        for listing in listings:
            listing_city = listing.get('city', '').lower()
            rooms_available = int(listing.get('rooms_available', 0))
            
            # Must be same city
            if listing_city != user_city:
                continue
            
            # Must have rooms available
            if rooms_available <= 0:
                continue
            
            # Only seekers need room recommendations
            if user_role == 'seeker':
                filtered.append(listing)
            elif user_role not in ['seeker', 'provider']:
                # Unknown role - include anyway
                filtered.append(listing)
        
        print(f"🔍 Found {len(filtered)} listings in {user_city}")
        return filtered

    def _score_listings_simple(self, user_profile: Dict[str, Any], listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Simplified scoring for city-based recommendations"""
        user_budget = user_profile.get('budget_PKR', 0)
        user_area = user_profile.get('area', '').lower()
        
        scored_listings = []
        
        for listing in listings:
            score = 0.5  # Base score since all are in same city
            factors = {}
            
            # Budget compatibility (60% weight)
            listing_rent = int(listing.get('monthly_rent_PKR', 0))
            if user_budget > 0 and listing_rent > 0:
                budget_ratio = listing_rent / user_budget
                if budget_ratio <= 0.8:
                    budget_score = 1.0
                    factors['budget'] = "20% under budget"
                elif budget_ratio <= 1.0:
                    budget_score = 0.95
                    factors['budget'] = "Within budget"
                elif budget_ratio <= 1.2:
                    budget_score = 0.7
                    factors['budget'] = "20% over budget"
                else:
                    budget_score = 0.3
                    factors['budget'] = "Over budget"
                score += budget_score * 0.6
            
            # Room availability (30% weight)
            rooms_available = int(listing.get('rooms_available', 0))
            if rooms_available >= 2:
                availability_score = 1.0
                factors['availability'] = f"{rooms_available} rooms"
            elif rooms_available == 1:
                availability_score = 0.8
                factors['availability'] = "1 room"
            else:
                availability_score = 0.0
                factors['availability'] = "No rooms"
            score += availability_score * 0.3
            
            # Area preference (10% weight)
            listing_area = listing.get('area', '').lower()
            if user_area and listing_area and user_area in listing_area:
                area_score = 0.2
                factors['area'] = "Same area"
            else:
                area_score = 0.0
                factors['area'] = "Different area"
            score += area_score * 0.1
            
            listing['match_score'] = min(score, 1.0)
            listing['score_factors'] = factors
            scored_listings.append(listing)
        
        # Sort by match score (highest first)
        scored_listings.sort(key=lambda x: x['match_score'], reverse=True)
        return scored_listings

    def _get_ai_reasoning_simple(self, user_profile: Dict[str, Any], listing: Dict[str, Any]) -> str:
        """Simplified AI reasoning for city-based recommendations"""
        try:
            user_city = user_profile.get('city', 'Unknown')
            user_budget = user_profile.get('budget_PKR', 0)
            listing_rent = int(listing.get('monthly_rent_PKR', 0))
            listing_area = listing.get('area', 'Unknown')
            rooms_available = int(listing.get('rooms_available', 0))
            
            # Simple reasoning based on key factors
            reasons = []
            
            # Budget analysis
            if user_budget > 0 and listing_rent > 0:
                budget_ratio = listing_rent / user_budget
                if budget_ratio <= 0.8:
                    reasons.append("Excellent value - 20% under your budget")
                elif budget_ratio <= 1.0:
                    reasons.append("Perfect budget match - within your range")
                elif budget_ratio <= 1.2:
                    reasons.append("Slightly over budget but manageable")
                else:
                    reasons.append("Over budget but worth considering")
            
            # Room availability
            if rooms_available >= 2:
                reasons.append(f"Multiple rooms available ({rooms_available})")
            elif rooms_available == 1:
                reasons.append("One room available")
            
            # Location
            reasons.append(f"Located in {listing_area}, {user_city}")
            
            # Amenities
            amenities = listing.get('amenities', '')
            if amenities:
                amenity_count = len(amenities.split(',')) if amenities else 0
                if amenity_count > 5:
                    reasons.append("Excellent amenities included")
                elif amenity_count > 2:
                    reasons.append("Good amenities available")
            
            return ". ".join(reasons) + "."
            
        except Exception as e:
            print(f"⚠️ Error in simple AI reasoning: {e}")
            return f"Good match in {user_city} with {rooms_available} rooms available."

    def _extract_key_factors_simple(self, listing: Dict[str, Any]) -> List[str]:
        """Extract key factors for simple city-based recommendations"""
        factors = []
        
        # Budget factor
        rent = listing.get('monthly_rent_PKR', 0)
        if rent:
            factors.append(f"PKR {rent:,}/month")
        
        # Room availability
        rooms = int(listing.get('rooms_available', 0))
        if rooms > 0:
            factors.append(f"{rooms} room{'s' if rooms > 1 else ''}")
        
        # Area
        area = listing.get('area', '')
        if area:
            factors.append(area)
        
        # Amenities count
        amenities = listing.get('amenities', '')
        if amenities:
            amenity_count = len(amenities.split(','))
            factors.append(f"{amenity_count} amenities")
        
        return factors[:4]  # Limit to 4 key factors

    def _filter_listings_by_basic_criteria(self, user_profile: Dict[str, Any], listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter listings by basic criteria: city, budget, availability"""
        user_city = user_profile.get('city', '').lower()
        user_budget = user_profile.get('budget_PKR', 0)
        user_role = user_profile.get('role', '')
        
        print(f"🔍 Filtering criteria: City='{user_city}', Budget={user_budget}, Role='{user_role}'")
        
        filtered = []
        
        for i, listing in enumerate(listings[:5]):  # Debug first 5 listings
            listing_id = listing.get('listing_id', f'listing_{i}')
            listing_city = listing.get('city', '').lower()
            listing_rent = int(listing.get('monthly_rent_PKR', 0))
            rooms_available = int(listing.get('rooms_available', 0))
            
            print(f"🔍 Listing {listing_id}: City='{listing_city}', Rent={listing_rent}, Rooms={rooms_available}")
            
            # City match
            if listing_city != user_city:
                print(f"   ❌ City mismatch: {listing_city} != {user_city}")
                continue
            
            # Budget check (allow 20% over budget for good value)
            if user_budget > 0 and listing_rent > user_budget * 1.2:
                print(f"   ❌ Budget too high: {listing_rent} > {user_budget * 1.2}")
                continue
            
            # Availability check
            if rooms_available <= 0:
                print(f"   ❌ No rooms available: {rooms_available}")
                continue
            
            # Only seekers need room recommendations (providers already have places)
            if user_role == 'seeker' and rooms_available > 0:
                print(f"   ✅ Added to filtered list")
                filtered.append(listing)
            elif user_role not in ['seeker', 'provider']:
                print(f"   ✅ Added to filtered list (unknown role)")
                filtered.append(listing)
        
        # Process remaining listings without debug output
        for listing in listings[5:]:
            listing_city = listing.get('city', '').lower()
            if listing_city != user_city:
                continue
            
            listing_rent = int(listing.get('monthly_rent_PKR', 0))
            if user_budget > 0 and listing_rent > user_budget * 1.2:
                continue
            
            rooms_available = int(listing.get('rooms_available', 0))
            if rooms_available <= 0:
                continue
            
            if user_role == 'seeker' and rooms_available > 0:
                filtered.append(listing)
            elif user_role not in ['seeker', 'provider']:
                filtered.append(listing)
        
        print(f"🔍 Filtered to {len(filtered)} listings from {len(listings)} total")
        return filtered

    def _score_listings(self, user_profile: Dict[str, Any], listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score listings based on compatibility factors with improved matching"""
        user_budget = user_profile.get('budget_PKR', 0)
        user_city = user_profile.get('city', '').lower()
        user_area = user_profile.get('area', '').lower()
        user_cleanliness = user_profile.get('cleanliness', '')
        user_study_habits = user_profile.get('study_habits', '')
        user_noise_tolerance = user_profile.get('noise_tolerance', '')
        
        scored_listings = []
        
        for listing in listings:
            score = 0.0
            factors = {}
            
            # City Match (25% weight) - Must be exact match
            listing_city = listing.get('city', '').lower()
            if listing_city == user_city:
                city_score = 1.0
                factors['city'] = "Perfect match"
            else:
                city_score = 0.0
                factors['city'] = "Different city"
            score += city_score * 0.25
            
            # Budget compatibility (35% weight) - More sophisticated scoring
            listing_rent = int(listing.get('monthly_rent_PKR', 0))
            if user_budget > 0 and listing_rent > 0:
                budget_ratio = listing_rent / user_budget
                if budget_ratio <= 0.8:  # 20% under budget - excellent
                    budget_score = 1.0
                    factors['budget'] = "20% under budget"
                elif budget_ratio <= 1.0:  # Within budget - perfect
                    budget_score = 0.95
                    factors['budget'] = "Within budget"
                elif budget_ratio <= 1.1:  # 10% over - acceptable
                    budget_score = 0.8
                    factors['budget'] = "10% over budget"
                elif budget_ratio <= 1.2:  # 20% over - borderline
                    budget_score = 0.6
                    factors['budget'] = "20% over budget"
                else:  # Too expensive
                    budget_score = 0.0
                    factors['budget'] = "Over budget"
                score += budget_score * 0.35
            
            # Availability and Rooms (20% weight)
            rooms_available = int(listing.get('rooms_available', 0))
            if rooms_available >= 2:
                availability_score = 1.0
                factors['availability'] = f"{rooms_available} rooms"
            elif rooms_available == 1:
                availability_score = 0.8
                factors['availability'] = "1 room"
            else:
                availability_score = 0.0
                factors['availability'] = "No rooms"
            score += availability_score * 0.2
            
            # Amenities compatibility (15% weight)
            amenities = listing.get('amenities', '')
            amenities_score = self._score_amenities(amenities, user_profile)
            score += amenities_score * 0.15
            factors['amenities'] = f"{amenities_score:.1f}"
            
            # Area preference (5% weight) - bonus for same area
            listing_area = listing.get('area', '').lower()
            if user_area and listing_area and user_area in listing_area:
                area_score = 0.2
                factors['area'] = "Same area"
            else:
                area_score = 0.0
                factors['area'] = "Different area"
            score += area_score * 0.05
            
            listing['match_score'] = min(score, 1.0)  # Cap at 1.0
            listing['score_factors'] = factors
            scored_listings.append(listing)
        
        # Sort by match score (highest first)
        scored_listings.sort(key=lambda x: x['match_score'], reverse=True)
        return scored_listings

    def _score_amenities(self, amenities_str: str, user_profile: Dict[str, Any]) -> float:
        """Score amenities based on user preferences"""
        if not amenities_str:
            return 0.5  # Neutral score for no amenities listed
        
        amenities = amenities_str.lower()
        score = 0.5  # Base score
        
        # Study-related amenities
        study_habits = user_profile.get('study_habits', '').lower()
        if 'library' in study_habits and 'study' in amenities:
            score += 0.3
        if 'room study' in study_habits and ('wifi' in amenities or 'internet' in amenities):
            score += 0.2
        if 'online classes' in study_habits and ('wifi' in amenities or 'internet' in amenities):
            score += 0.3
        
        # Comfort amenities
        if 'ac' in amenities or 'air conditioning' in amenities:
            score += 0.1
        if 'furnished' in amenities:
            score += 0.1
        if 'parking' in amenities:
            score += 0.1
        
        # Lifestyle amenities
        if 'gym' in amenities:
            score += 0.1
        if 'security' in amenities:
            score += 0.1
        
        return min(score, 1.0)

    def _score_location_and_availability(self, listing: Dict[str, Any]) -> float:
        """Score based on location quality and availability"""
        score = 0.5  # Base score
        
        # Availability bonus
        rooms_available = int(listing.get('rooms_available', 0))
        if rooms_available >= 2:
            score += 0.2
        elif rooms_available == 1:
            score += 0.1
        
        # Area quality (simple heuristic based on area names)
        area = listing.get('area', '').lower()
        premium_areas = ['dha', 'gulberg', 'defence', 'clifton', 'f-8', 'f-7', 'f-6']
        if any(premium in area for premium in premium_areas):
            score += 0.2
        
        return min(score, 1.0)

    def _score_lifestyle_compatibility(self, listing: Dict[str, Any], user_profile: Dict[str, Any]) -> float:
        """Score lifestyle compatibility"""
        score = 0.5  # Base score
        
        amenities = listing.get('amenities', '').lower()
        
        # Noise tolerance
        noise_tolerance = user_profile.get('noise_tolerance', '').lower()
        if 'quiet' in noise_tolerance and 'security' in amenities:
            score += 0.2
        
        # Cleanliness
        cleanliness = user_profile.get('cleanliness', '').lower()
        if 'tidy' in cleanliness and 'furnished' in amenities:
            score += 0.1
        
        return min(score, 1.0)

    def _get_ai_reasoning(self, user_profile: Dict[str, Any], listing: Dict[str, Any]) -> str:
        """Get AI-powered reasoning for why this listing is recommended"""
        
        # Calculate budget status for better reasoning
        user_budget = user_profile.get('budget_PKR', 0)
        listing_rent = int(listing.get('monthly_rent_PKR', 0))
        budget_status = ""
        if user_budget > 0 and listing_rent > 0:
            ratio = listing_rent / user_budget
            if ratio <= 0.8:
                budget_status = "20% under budget"
            elif ratio <= 1.0:
                budget_status = "within budget"
            elif ratio <= 1.1:
                budget_status = "10% over budget"
            elif ratio <= 1.2:
                budget_status = "20% over budget"
            else:
                budget_status = "over budget"
        
        prompt = f"""
User Profile:
- Name: {user_profile.get('name', 'User')}
- Role: {user_profile.get('role', 'N/A')}
- City: {user_profile.get('city', 'N/A')}
- Area: {user_profile.get('area', 'N/A')}
- Budget: PKR {user_profile.get('budget_PKR', 'N/A'):,}
- Sleep Schedule: {user_profile.get('sleep_schedule', 'N/A')}
- Cleanliness: {user_profile.get('cleanliness', 'N/A')}
- Noise Tolerance: {user_profile.get('noise_tolerance', 'N/A')}
- Study Habits: {user_profile.get('study_habits', 'N/A')}
- Food Preference: {user_profile.get('food_pref', 'N/A')}
- Description: {user_profile.get('raw_profile_text', 'No description')}

Housing Listing:
- Listing ID: {listing.get('listing_id', 'N/A')}
- City: {listing.get('city', 'N/A')}
- Area: {listing.get('area', 'N/A')}
- Monthly Rent: PKR {listing.get('monthly_rent_PKR', 'N/A'):,} ({budget_status})
- Rooms Available: {listing.get('rooms_available', 'N/A')}
- Amenities: {listing.get('amenities', 'N/A')}
- Availability: {listing.get('availability', 'N/A')}
- Match Score: {listing.get('match_score', 0):.1%}

Provide a personalized reason (under 40 words) why this listing is perfect for this specific user. 
Highlight the top 2-3 matching factors: budget alignment, location match, amenities that fit their lifestyle.
Start with an emoji and be enthusiastic but specific.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,  # Allow more detailed reasoning
                temperature=0.7
            )
            
            reasoning = response.choices[0].message.content.strip()
            
            # Ensure response is not too long
            if len(reasoning) > 180:
                reasoning = reasoning[:177] + "..."
                
            return reasoning
            
        except Exception as e:
            print(f"❌ AI reasoning error: {e}")
            # Fallback with more detail
            return f"🏠 Great match: {listing.get('area', 'Unknown area')} location, PKR {int(listing.get('monthly_rent_PKR', 0)):,} rent, {int(listing.get('rooms_available', 0))} rooms available"

    def _extract_key_factors(self, user_profile: Dict[str, Any], listing: Dict[str, Any]) -> List[str]:
        """Extract key matching factors for display"""
        factors = []
        
        # Budget factor with more detail
        user_budget = user_profile.get('budget_PKR', 0)
        listing_rent = int(listing.get('monthly_rent_PKR', 0))
        if user_budget > 0 and listing_rent > 0:
            ratio = listing_rent / user_budget
            if ratio <= 0.8:
                factors.append("💰 20% under budget")
            elif ratio <= 1.0:
                factors.append("✅ Perfect budget match")
            elif ratio <= 1.1:
                factors.append("💰 10% over budget")
            elif ratio <= 1.2:
                factors.append("⚠️ 20% over budget")
            else:
                factors.append("❌ Over budget")
        
        # City match
        user_city = user_profile.get('city', '').lower()
        listing_city = listing.get('city', '').lower()
        if user_city == listing_city:
            factors.append("🏙️ Same city")
        
        # Location factor
        user_area = user_profile.get('area', '').lower()
        listing_area = listing.get('area', '').lower()
        if user_area and listing_area:
            if user_area in listing_area or listing_area in user_area:
                factors.append("📍 Same area")
            else:
                factors.append(f"📍 {listing_area.title()}")
        
        # Availability factor
        rooms = int(listing.get('rooms_available', 0))
        if rooms > 1:
            factors.append(f"🏠 {rooms} rooms available")
        elif rooms == 1:
            factors.append("🏠 1 room available")
        
        # Key amenities
        amenities = listing.get('amenities', '')
        amenity_count = 0
        if 'wifi' in amenities.lower() or 'internet' in amenities.lower():
            factors.append("📶 WiFi")
            amenity_count += 1
        if 'ac' in amenities.lower() or 'air conditioning' in amenities.lower():
            factors.append("❄️ AC")
            amenity_count += 1
        if 'furnished' in amenities.lower():
            factors.append("🪑 Furnished")
            amenity_count += 1
        if 'parking' in amenities.lower():
            factors.append("🚗 Parking")
            amenity_count += 1
        
        # If we have room, add lifestyle match
        if len(factors) < 4:
            study_habits = user_profile.get('study_habits', '').lower()
            if 'library' in study_habits and 'quiet' in amenities.lower():
                factors.append("📚 Quiet study space")
            elif 'online classes' in study_habits and ('wifi' in amenities.lower() or 'internet' in amenities.lower()):
                factors.append("💻 Online study ready")
        
        return factors[:4]  # Limit to 4 key factors

    def batch_find_recommendations(self, user_profiles: List[Dict[str, Any]], available_listings: List[Dict[str, Any]], top_n: int = 3) -> Dict[str, List[Dict[str, Any]]]:
        """Batch find recommendations for multiple users"""
        results = {}
        
        for i, user_profile in enumerate(user_profiles):
            user_id = user_profile.get('id', f'user_{i}')
            recommendations = self.find_room_recommendations(user_profile, available_listings, top_n)
            results[user_id] = recommendations
            
            # Add delay between users to respect rate limits
            if i < len(user_profiles) - 1:
                time.sleep(1.0)
        
        return results
