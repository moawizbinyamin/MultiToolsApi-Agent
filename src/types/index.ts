export interface User {
  id: string
  email: string
  name?: string
}

export interface RoommateProfile {
  id: string
  name: string
  email: string
  city: string
  area: string
  budget_PKR: number
  sleep_schedule: string
  cleanliness: string
  noise_tolerance: string
  study_habits: string
  food_pref: string
  role: string
  raw_profile_text?: string
}

export interface Match {
  profile: RoommateProfile
  compatibility_score: number
  match_factors: {
    sleep_schedule: number
    cleanliness: number
    noise_tolerance: number
    study_habits: number
    budget: number
    location: number
    lifestyle: number
  }
  match_reasons: string[]
  potential_issues: string[]
  red_flag: string
  wingman_advice: string
}

export interface HouseListing {
  listing_id: string
  city: string
  area: string
  monthly_rent_PKR: number
  rooms_available: number
  amenities: string
  availability: string
}

export interface MatchingScore {
  profile: RoommateProfile
  similarityIndex: number
  compatibilityFactors: {
    location: number
    budget: number
    lifestyle: number
    preferences: number
  }
  suggestedPlaces: HouseListing[]
}

export interface AuthContextType {
  user: User | null
  signUp: (email: string, password: string, name: string) => Promise<void>
  signIn: (email: string, password: string) => Promise<void>
  signOut: () => Promise<void>
  loading: boolean
}