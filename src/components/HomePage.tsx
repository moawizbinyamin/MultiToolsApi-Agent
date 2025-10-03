import React, { useState, useEffect, useCallback } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useNavigate } from 'react-router-dom'
import { csvApi } from '../lib/csvApi'
import { RoommateProfile, HouseListing, MatchingScore, Match } from '../types'
import AgentDashboard from './AgentDashboard'

const HomePage: React.FC = () => {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const [, setProfiles] = useState<RoommateProfile[]>([])
  const [houseListings, setHouseListings] = useState<HouseListing[]>([])
  const [matches, setMatches] = useState<Match[]>([])
  const [loading, setLoading] = useState(true)
  const [loadingMore, setLoadingMore] = useState(false)
  const [activeTab, setActiveTab] = useState<'matches' | 'places' | 'recommended'>('matches')
  const [isStatusCardVisible, setIsStatusCardVisible] = useState(false)
  const [hasProfile, setHasProfile] = useState<boolean | null>(null)
  const [matchesLimit, setMatchesLimit] = useState(3)
  const [roomRecommendations, setRoomRecommendations] = useState<Array<{
    listing: HouseListing;
    match_score: number;
    ai_reasoning: string;
    rank: number;
    key_factors: string[];
  }>>([])
  const [loadingRecommendations, setLoadingRecommendations] = useState(false)
  const [userRole, setUserRole] = useState<string>('')
  const [loadingMatches, setLoadingMatches] = useState(false)

  const loadData = useCallback(async () => {
    try {
      setLoading(true)
      
      if (!user?.id) {
        console.log('⚠️ No user ID available')
        setLoading(false)
        return
      }

      console.log('🔄 Loading data for user:', user.id)
      
      const [profilesResponse, listingsResponse] = await Promise.all([
        csvApi.getAllProfiles(),
        csvApi.getHouseListings()
      ])
      
      console.log('📊 Profiles response:', profilesResponse)
      console.log('🏠 Listings response:', listingsResponse)
      
      // Check if current user has a complete profile
      const profileCompleteResponse = await csvApi.checkProfileComplete(user.id)
      const isComplete = profileCompleteResponse.is_complete
      setHasProfile(isComplete)

      // Get user's role if they have a complete profile
      if (isComplete) {
        try {
          const profileResponse = await csvApi.getProfile(user.id)
          if (profileResponse.success && profileResponse.profile) {
            setUserRole(profileResponse.profile.role || '')
          }
        } catch (error) {
          console.error('Error fetching user role:', error)
        }
      }
      
      console.log('✅ Profile complete:', isComplete)
      
      setProfiles(profilesResponse.profiles || [])
      setHouseListings(listingsResponse.listings || [])
      
      // Don't automatically load matches - let user trigger it
      console.log('ℹ️ Profile complete, matches will load when user clicks "Find Matches" button')
      setMatches([])
    } catch (error) {
      console.error('Error loading data:', error)
    } finally {
      setLoading(false)
    }
  }, [user?.id, matchesLimit])

  useEffect(() => {
    loadData()
  }, [loadData])

  useEffect(() => {
    // Redirect to profile setup if user doesn't have a profile and hasn't skipped
    if (hasProfile === false && !localStorage.getItem('userSkippedProfile')) {
      navigate('/profile')
    }
  }, [hasProfile, navigate])

  const findMatches = async () => {
    if (!user?.id) return

    setLoadingMatches(true)
    try {
      console.log('🔍 Finding roommate matches...')
      const matchesResponse = await csvApi.getMatches(user.id, 3)

      if (matchesResponse.success && matchesResponse.matches) {
        setMatches(matchesResponse.matches)
        console.log(`✅ Found ${matchesResponse.matches.length} roommate matches`)
      } else {
        console.error('❌ Failed to find matches')
        setMatches([])
      }
    } catch (error) {
      console.error('❌ Error finding matches:', error)
      setMatches([])
    } finally {
      setLoadingMatches(false)
    }
  }

  const loadRoomRecommendations = async () => {
    if (!user?.id) return

    setLoadingRecommendations(true)
    try {
      console.log('🏠 Loading AI-powered room recommendations...')
      const response = await csvApi.getRoomRecommendations(user.id, 3)

      if (response.success && response.recommendations) {
        setRoomRecommendations(response.recommendations)
        console.log(`✅ Loaded ${response.recommendations.length} room recommendations`)
      } else {
        console.error('❌ Failed to load room recommendations')
        setRoomRecommendations([])
      }
    } catch (error) {
      console.error('❌ Error loading room recommendations:', error)
      setRoomRecommendations([])
    } finally {
      setLoadingRecommendations(false)
    }
  }

  const loadMoreMatches = async () => {
    if (!user?.id) return
    
    setLoadingMore(true)
    try {
      const currentOffset = matches.length
      const additionalLimit = 7  // Load 7 more to make it 10 total
      
      console.log(`🔍 Loading ${additionalLimit} more matches (offset: ${currentOffset})...`)
      
      // Get additional matches without AI analysis (they'll have placeholders)
      const matchesResponse = await csvApi.getMatches(user.id, additionalLimit, currentOffset)
      
      if (matchesResponse.success) {
        const additionalMatches = matchesResponse.matches
        
        // Analyze the new matches with AI
        if (additionalMatches.length > 0) {
          console.log(`🤖 Analyzing ${additionalMatches.length} additional matches...`)
          
          try {
            // Create indices for the new matches (starting from current length)
            const matchesToAnalyze = additionalMatches.map((_, index) => currentOffset + index)
            const analysisResponse = await csvApi.analyzeAdditionalMatches(user.id, matchesToAnalyze)
            
            if (analysisResponse.success) {
              // Update matches with AI analysis
              additionalMatches.forEach((match, index) => {
                const globalIndex = currentOffset + index
                if (analysisResponse.analyses[globalIndex]) {
                  match.red_flag = analysisResponse.analyses[globalIndex].red_flag
                  match.wingman_advice = analysisResponse.analyses[globalIndex].wingman_advice
                }
              })
              console.log(`✅ AI analysis complete for ${additionalMatches.length} matches`)
            }
          } catch (analysisError) {
            console.error('❌ AI analysis failed for additional matches:', analysisError)
            // Keep placeholder text if analysis fails
          }
        }
        
        // Append new matches to existing ones
        setMatches(prevMatches => [...prevMatches, ...additionalMatches])
        setMatchesLimit(prevLimit => prevLimit + additionalLimit)
      }
    } catch (error) {
      console.error('Error loading more matches:', error)
    } finally {
      setLoadingMore(false)
    }
  }

  const handleLogout = async () => {
    try {
      await signOut()
      navigate('/login')
    } catch (error) {
      console.error('Error signing out:', error)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-400 mx-auto mb-4"></div>
          <p className="text-cyan-400 font-mono">Loading NawaSheher...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-black text-white">
      {/* Header */}
      <header className="border-b border-cyan-900/50 bg-black/90 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-cyan-400 to-purple-500 rounded-lg flex items-center justify-center">
                <span className="text-black font-bold text-sm">🏠</span>
              </div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent">
                NAWA<span className="text-cyan-400">SHEHER</span>
              </h1>
            </div>
            
            <div className="flex items-center space-x-4">
              {/* User Profile Info */}
              <div className="flex items-center space-x-3">
                <div className="text-right">
                  <div className="text-sm font-medium text-cyan-400">
                    {user?.name || user?.email}
                  </div>
                  <div className="text-xs text-gray-400">
                    {hasProfile && userRole ? `${userRole} • Complete` : 'Profile Incomplete'}
                  </div>
                </div>
                <div className="w-8 h-8 bg-gradient-to-r from-cyan-400 to-purple-500 rounded-full flex items-center justify-center">
                  <span className="text-black font-bold text-xs">
                    {(user?.name || user?.email || 'U').charAt(0).toUpperCase()}
                  </span>
                </div>
              </div>
              
              {/* Action Buttons */}
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => navigate('/profile')}
                  className="px-3 py-2 bg-cyan-600/20 text-cyan-400 border border-cyan-600/30 rounded-lg hover:bg-cyan-600/30 transition-colors text-sm"
                >
                  Profile
                </button>
                <button
                  onClick={handleLogout}
                  className="px-3 py-2 bg-red-600/20 text-red-400 border border-red-600/30 rounded-lg hover:bg-red-600/30 transition-colors text-sm"
                >
                  Logout
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* System Status Card */}
        <div className="mb-8">
          <div className="bg-gray-900/50 border border-cyan-900/50 rounded-xl p-4 backdrop-blur-sm">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
                <span className="text-sm font-mono text-green-400">SYSTEM ONLINE</span>
                <span className="text-xs text-gray-400">CSV Backend Active</span>
              </div>
              <button
                onClick={() => setIsStatusCardVisible(!isStatusCardVisible)}
                className="text-cyan-400 hover:text-cyan-300 transition-colors"
              >
                {isStatusCardVisible ? '▼' : '▶'}
              </button>
            </div>
            
            {isStatusCardVisible && (
              <div className="mt-4 pt-4 border-t border-gray-700/50 text-sm font-mono space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-400">Data Source:</span>
                  <span className="text-cyan-400">Local CSV Files</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Total Profiles:</span>
                  <span className="text-green-400">{matches.length + 1}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">House Listings:</span>
                  <span className="text-green-400">{houseListings.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Matching Engine:</span>
                  <span className="text-cyan-400">AI-Powered</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex space-x-1 mb-8 bg-gray-900/30 p-1 rounded-xl border border-gray-700/50">
          <button
            onClick={() => setActiveTab('matches')}
            className={`flex-1 py-3 px-6 rounded-lg font-medium transition-all ${
              activeTab === 'matches'
                ? 'bg-cyan-600/20 text-cyan-400 border border-cyan-600/30'
                : 'text-gray-400 hover:text-white hover:bg-gray-800/50'
            }`}
          >
            🤝 Roommate Matches ({matches.length})
          </button>
          <button
            onClick={() => setActiveTab('places')}
            className={`flex-1 py-3 px-6 rounded-lg font-medium transition-all ${
              activeTab === 'places'
                ? 'bg-purple-600/20 text-purple-400 border border-purple-600/30'
                : 'text-gray-400 hover:text-white hover:bg-gray-800/50'
            }`}
          >
            🏠 Places ({houseListings.length})
          </button>
          <button
            onClick={() => setActiveTab('recommended')}
            className={`flex-1 py-3 px-6 rounded-lg font-medium transition-all ${
              activeTab === 'recommended'
                ? 'bg-green-600/20 text-green-400 border border-green-600/30'
                : 'text-gray-400 hover:text-white hover:bg-gray-800/50'
            }`}
          >
            🤖 AI Recommendations ({roomRecommendations.length})
          </button>
          <button
            onClick={() => setActiveTab('agents')}
            className={`flex-1 py-3 px-6 rounded-lg font-medium transition-all ${
              activeTab === 'agents'
                ? 'bg-orange-600/20 text-orange-400 border border-orange-600/30'
                : 'text-gray-400 hover:text-white hover:bg-gray-800/50'
            }`}
          >
            🤖 Agent Dashboard
          </button>
        </div>

        {/* Content */}
        {activeTab === 'matches' && (
          <div>
            <h2 className="text-2xl font-bold mb-6 bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              Compatible Roommates
            </h2>
            
            {loadingMatches ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-400 mx-auto mb-4"></div>
                <h3 className="text-xl font-semibold text-gray-300 mb-2">Finding matches...</h3>
                <p className="text-gray-400">AI is analyzing compatible roommates in your area</p>
              </div>
            ) : matches.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🔍</div>
                <h3 className="text-xl font-semibold text-gray-300 mb-2">
                  {hasProfile === false 
                    ? "Complete your profile to find matches" 
                    : "Ready to find your perfect roommate?"
                  }
                </h3>
                <p className="text-gray-400 mb-6">
                  {hasProfile === false 
                    ? "Complete your profile to find compatible roommates"
                    : "Click the button below to find AI-powered roommate matches"
                  }
                </p>
                {hasProfile === false ? (
                  <button
                    onClick={() => navigate('/profile')}
                    className="px-6 py-3 bg-cyan-600/20 text-cyan-400 border border-cyan-600/30 rounded-lg hover:bg-cyan-600/30 transition-colors"
                  >
                    Complete Profile
                  </button>
                ) : (
                  <button
                    onClick={findMatches}
                    className="px-8 py-4 bg-gradient-to-r from-cyan-600 to-purple-600 text-white rounded-lg hover:from-cyan-700 hover:to-purple-700 transition-colors font-medium text-lg"
                  >
                    🤖 Find My Matches
                  </button>
                )}
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {matches.filter(match => match && match.profile).map((match, index) => (
                  <div key={match.profile.id} className="bg-gray-900/50 border border-cyan-900/50 rounded-xl p-6 backdrop-blur-sm hover:border-cyan-600/50 transition-colors">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-white">{match.profile.name}</h3>
                      <div className="flex items-center space-x-2">
                        <div className="w-3 h-3 bg-green-400 rounded-full"></div>
                        <span className="text-sm text-green-400 font-mono">
                          {Math.round(match.compatibility_score * 100)}%
                        </span>
                      </div>
                    </div>
                    
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-400">Location:</span>
                        <span className="text-cyan-400">{match.profile.area}, {match.profile.city}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Budget:</span>
                        <span className="text-green-400">PKR {match.profile.budget_PKR?.toLocaleString()}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Role:</span>
                        <span className="text-purple-400 capitalize">{match.profile.role}</span>
                      </div>
                    </div>

                    {/* Match Factors */}
                    <div className="mt-4 pt-4 border-t border-gray-700/50">
                      <h4 className="text-xs font-semibold text-gray-400 mb-2">COMPATIBILITY FACTORS</h4>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        <div className="flex justify-between">
                          <span>Sleep:</span>
                          <span className="text-cyan-400">{match.match_factors?.sleep_schedule ? Math.round(match.match_factors.sleep_schedule) : 0}%</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Clean:</span>
                          <span className="text-cyan-400">{match.match_factors?.cleanliness ? Math.round(match.match_factors.cleanliness) : 0}%</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Noise:</span>
                          <span className="text-cyan-400">{match.match_factors?.noise_tolerance ? Math.round(match.match_factors.noise_tolerance) : 0}%</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Study:</span>
                          <span className="text-cyan-400">{match.match_factors?.study_habits ? Math.round(match.match_factors.study_habits) : 0}%</span>
                        </div>
                      </div>
                    </div>

                    {/* AI Agent Insights */}
                    <div className="mt-4 pt-4 border-t border-gray-700/50 space-y-3">
                      {/* AI Analysis Pending */}
                      {(match.red_flag === "Click 'Load More' for AI analysis" || match.wingman_advice === "AI insights available on demand") && (
                        <div className="bg-yellow-900/20 border border-yellow-600/30 rounded-lg p-3">
                          <h4 className="text-xs font-semibold text-yellow-400 mb-1 flex items-center">
                            <span className="mr-1">🤖</span> AI ANALYSIS PENDING
                          </h4>
                          <p className="text-xs text-yellow-300">Click "Load More" to get AI insights for this match</p>
                        </div>
                      )}

                      {/* Red Flag Agent */}
                      {match.red_flag && match.red_flag !== "No major red flags detected" && match.red_flag !== "Analysis unavailable" && match.red_flag !== "Click 'Load More' for AI analysis" && (
                        <div className="bg-red-900/20 border border-red-600/30 rounded-lg p-3">
                          <h4 className="text-xs font-semibold text-red-400 mb-1 flex items-center">
                            <span className="mr-1">🚩</span> RED FLAG ALERT
                          </h4>
                          <p className="text-xs text-red-300">{match.red_flag}</p>
                        </div>
                      )}
                      
                      {/* Wingman Agent */}
                      {match.wingman_advice && match.wingman_advice !== "AI insights available on demand" && (
                        <div className="bg-blue-900/20 border border-blue-600/30 rounded-lg p-3">
                          <h4 className="text-xs font-semibold text-blue-400 mb-1 flex items-center">
                            <span className="mr-1">🎯</span> WINGMAN ADVICE
                          </h4>
                          <p className="text-xs text-blue-300">{match.wingman_advice}</p>
                        </div>
                      )}
                      
                      {/* No red flags detected */}
                      {match.red_flag === "No major red flags detected" && (
                        <div className="bg-green-900/20 border border-green-600/30 rounded-lg p-2">
                          <p className="text-xs text-green-400 flex items-center">
                            <span className="mr-1">✅</span> No major red flags detected
                          </p>
                        </div>
                      )}
                    </div>

                    {/* Match Reasons - Condensed */}
                    {match.match_reasons && match.match_reasons.length > 0 && (
                      <div className="mt-4 pt-4 border-t border-gray-700/50">
                        <h4 className="text-xs font-semibold text-green-400 mb-2">COMPATIBILITY HIGHLIGHTS</h4>
                        <div className="text-xs text-gray-300">
                          <span>{match.match_reasons.slice(0, 2).join(" • ")}</span>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Load More Button */}
            {matches.length > 0 && matches.length >= matchesLimit && (
              <div className="text-center mt-8">
                <button
                  onClick={loadMoreMatches}
                  disabled={loadingMore}
                  className="px-6 py-3 bg-cyan-600/20 text-cyan-400 border border-cyan-600/30 rounded-lg hover:bg-cyan-600/30 transition-colors disabled:opacity-50"
                >
                  {loadingMore ? 'Loading...' : 'Load More Matches'}
                </button>
              </div>
            )}
          </div>
        )}

        {activeTab === 'places' && (
          <div>
            <h2 className="text-2xl font-bold mb-6 bg-gradient-to-r from-purple-400 to-pink-500 bg-clip-text text-transparent">
              Available Places
            </h2>
            
            {houseListings.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🏠</div>
                <h3 className="text-xl font-semibold text-gray-300 mb-2">No listings available</h3>
                <p className="text-gray-400">Check back later for new housing options</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {houseListings.map((listing) => (
                  <div key={listing.listing_id} className="bg-gray-900/50 border border-purple-900/50 rounded-xl p-6 backdrop-blur-sm hover:border-purple-600/50 transition-colors h-full flex flex-col">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-white">{listing.area}</h3>
                      <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                        listing.availability === 'Available' 
                          ? 'bg-green-600/20 text-green-400 border border-green-600/30'
                          : 'bg-red-600/20 text-red-400 border border-red-600/30'
                      }`}>
                        {listing.availability}
                      </div>
                    </div>
                    
                    <div className="space-y-2 text-sm flex-grow">
                      <div className="flex justify-between">
                        <span className="text-gray-400">City:</span>
                        <span className="text-purple-400">{listing.city}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Rent:</span>
                        <span className="text-green-400">PKR {listing.monthly_rent_PKR?.toLocaleString()}/month</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Rooms:</span>
                        <span className="text-cyan-400">{listing.rooms_available}</span>
                      </div>
                    </div>

                    {/* Amenities */}
                    <div className="mt-4 pt-4 border-t border-gray-700/50">
                      <h4 className="text-xs font-semibold text-gray-400 mb-2">AMENITIES</h4>
                      <div className="flex flex-wrap gap-1">
                        {listing.amenities && typeof listing.amenities === 'string' && 
                          listing.amenities.replace(/[[\]']/g, '').split(', ').slice(0, 4).map((amenity, idx) => (
                            <span key={idx} className="px-2 py-1 bg-purple-600/20 text-purple-300 rounded text-xs">
                              {amenity.trim()}
                            </span>
                          ))
                        }
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'recommended' && (
          <div>
            <h2 className="text-2xl font-bold mb-6 bg-gradient-to-r from-green-400 to-emerald-500 bg-clip-text text-transparent">
              🤖 AI-Powered Room Recommendations
            </h2>
            
            {loadingRecommendations ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-400 mx-auto mb-4"></div>
                <h3 className="text-xl font-semibold text-gray-300 mb-2">AI is analyzing...</h3>
                <p className="text-gray-400">Finding the perfect rooms for your lifestyle</p>
              </div>
            ) : roomRecommendations.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🏠</div>
                <h3 className="text-xl font-semibold text-gray-300 mb-2">
                  {user?.id && hasProfile && userRole === 'provider' ? 
                    "You're a Provider!" : 
                    "Ready to find your perfect room?"
                  }
                </h3>
                <p className="text-gray-400 mb-6">
                  {user?.id && hasProfile && userRole === 'provider' ? 
                    "As a provider, you're offering a place to others. Room recommendations are for seekers looking for accommodation." :
                    "Get AI-powered room recommendations based on your preferences and budget"
                  }
                </p>
                {user?.id && hasProfile && userRole === 'provider' ? (
                  <div className="mt-4">
                    <p className="text-green-400 text-sm mb-2">💡 Provider Tip:</p>
                    <p className="text-gray-400 text-sm">
                      Check the "Roommate Matches" tab to find compatible seekers for your available space!
                    </p>
                  </div>
                ) : hasProfile === false ? (
                  <button
                    onClick={() => navigate('/profile')}
                    className="px-6 py-3 bg-green-600/20 text-green-400 border border-green-600/30 rounded-lg hover:bg-green-600/30 transition-colors"
                  >
                    Complete Profile
                  </button>
                ) : (
                  <button
                    onClick={loadRoomRecommendations}
                    className="px-8 py-4 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg hover:from-green-700 hover:to-emerald-700 transition-colors font-medium text-lg"
                  >
                    🤖 Find My Room
                  </button>
                )}
              </div>
            ) : (
              <div className="space-y-6">
                {roomRecommendations.map((rec, index) => (
                  <div key={rec.listing.listing_id} className="bg-gradient-to-r from-gray-900/50 to-gray-800/50 border border-green-600/30 rounded-xl p-6 backdrop-blur-sm hover:border-green-500/50 transition-all duration-300">
                    {/* Header with rank and match score */}
                    <div className="flex items-center justify-between mb-4">
                      <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 bg-gradient-to-r from-green-600 to-emerald-600 rounded-full flex items-center justify-center text-white font-bold">
                          #{rec.rank}
                        </div>
                        <h3 className="text-xl font-semibold text-white">{rec.listing.area}</h3>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-3 h-3 bg-green-400 rounded-full"></div>
                        <span className="text-sm text-green-400 font-mono">
                          {Math.round(rec.match_score * 100)}% Match
                        </span>
                      </div>
                    </div>

                    {/* AI Reasoning */}
                    <div className="bg-green-900/20 border border-green-600/30 rounded-lg p-4 mb-4">
                      <h4 className="text-sm font-semibold text-green-400 mb-2 flex items-center">
                        <span className="mr-2">🤖</span> AI Reasoning
                      </h4>
                      <p className="text-green-300 text-sm">{rec.ai_reasoning}</p>
                    </div>

                    {/* Listing Details */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                      <div className="space-y-2">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Location:</span>
                          <span className="text-cyan-400">{rec.listing.city}, {rec.listing.area}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Monthly Rent:</span>
                          <span className="text-green-400">PKR {rec.listing.monthly_rent_PKR?.toLocaleString()}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Rooms Available:</span>
                          <span className="text-purple-400">{rec.listing.rooms_available}</span>
                        </div>
                      </div>
                      <div className="space-y-2">
                        <div className="flex justify-between">
                          <span className="text-gray-400">Availability:</span>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            rec.listing.availability === 'Available' 
                              ? 'bg-green-600/20 text-green-400 border border-green-600/30'
                              : 'bg-red-600/20 text-red-400 border border-red-600/30'
                          }`}>
                            {rec.listing.availability}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-400">Listing ID:</span>
                          <span className="text-gray-400 font-mono text-xs">{rec.listing.listing_id}</span>
                        </div>
                      </div>
                    </div>

                    {/* Key Factors */}
                    <div className="mb-4">
                      <h4 className="text-xs font-semibold text-gray-400 mb-2">KEY MATCHING FACTORS</h4>
                      <div className="flex flex-wrap gap-2">
                        {rec.key_factors.map((factor: string, idx: number) => (
                          <span key={idx} className="px-2 py-1 bg-green-600/20 text-green-300 rounded text-xs border border-green-600/30">
                            {factor}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Amenities */}
                    {rec.listing.amenities && (
                      <div className="mb-4">
                        <h4 className="text-xs font-semibold text-gray-400 mb-2">AMENITIES</h4>
                        <div className="flex flex-wrap gap-1">
                          {rec.listing.amenities.replace(/[[\]']/g, '').split(', ').slice(0, 6).map((amenity: string, idx: number) => (
                            <span key={idx} className="px-2 py-1 bg-purple-600/20 text-purple-300 rounded text-xs">
                              {amenity.trim()}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Action Buttons */}
                    <div className="flex justify-end space-x-3 pt-4 border-t border-gray-700/50">
                      <button className="px-4 py-2 bg-green-600/20 text-green-400 border border-green-600/30 rounded-lg hover:bg-green-600/30 transition-colors text-sm">
                        View Details
                      </button>
                      <button className="px-4 py-2 bg-cyan-600 text-black rounded-lg hover:bg-cyan-700 transition-colors text-sm font-medium">
                        Contact Provider
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'agents' && (
          <div>
            <h2 className="text-2xl font-bold mb-6 bg-gradient-to-r from-orange-400 to-red-500 bg-clip-text text-transparent">
              🤖 Multi-Agent System Dashboard
            </h2>
            <AgentDashboard />
          </div>
        )}
      </div>
    </div>
  )
}

export default HomePage