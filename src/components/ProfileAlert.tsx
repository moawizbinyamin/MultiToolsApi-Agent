import React, { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { csvApi } from '../lib/csvApi'
import { RoommateProfile } from '../types'

const ProfileAlert: React.FC = () => {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [existingProfile, setExistingProfile] = useState<RoommateProfile | null>(null)
  const [hasCompleteProfile, setHasCompleteProfile] = useState<boolean | null>(null)

  const checkExistingProfile = useCallback(async () => {
    if (!user?.id) return

    try {
      const [profileResponse, completeResponse] = await Promise.all([
        csvApi.getProfile(user.id),
        csvApi.checkProfileComplete(user.id)
      ])
      
      if (profileResponse.success && profileResponse.profile) {
        setExistingProfile(profileResponse.profile)
        setHasCompleteProfile(completeResponse.is_complete)
      } else {
        setHasCompleteProfile(false)
      }
    } catch (error) {
      console.error('Error checking profile:', error)
      setHasCompleteProfile(false)
    }
  }, [user?.id])

  useEffect(() => {
    checkExistingProfile()
  }, [checkExistingProfile])

  const handleSkip = () => {
    localStorage.setItem('userSkippedProfile', 'true')
    navigate('/')
  }

  const handleFormClick = () => {
    navigate('/profile/form')
  }

  const handleChatClick = () => {
    navigate('/profile/chat')
  }

  const handleUpdateProfile = () => {
    navigate('/profile/form')
  }

  // Don't render if we haven't checked yet
  if (hasCompleteProfile === null) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-400 mx-auto mb-4"></div>
          <p className="text-cyan-400 font-mono">Checking profile...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-black text-white">
      {/* Header */}
      <header className="border-b border-cyan-900/50 bg-black/90 backdrop-blur-sm">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-cyan-400 to-purple-500 rounded-lg flex items-center justify-center">
                <span className="text-black font-bold text-sm">🏠</span>
              </div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent">
                NAWA<span className="text-cyan-400">SHEHER</span>
              </h1>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent mb-4">
            Welcome to NawaSheher!
          </h2>
          <p className="text-gray-400 text-lg">
            Your AI-powered roommate matching platform
          </p>
        </div>

        {hasCompleteProfile ? (
          // User has complete profile - show profile summary
          <div className="bg-gradient-to-r from-green-900/20 to-cyan-900/20 border border-green-600/30 rounded-xl p-8 backdrop-blur-sm">
            <div className="text-center mb-6">
              <div className="w-16 h-16 bg-green-600/20 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">✅</span>
              </div>
              <h3 className="text-2xl font-bold text-green-400 mb-2">Profile Complete!</h3>
              <p className="text-gray-300">Your profile is ready for matching</p>
            </div>

            {existingProfile && (
              <div className="bg-gray-900/50 rounded-lg p-6 mb-6">
                <h4 className="text-lg font-semibold text-cyan-400 mb-4">Your Profile Summary</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-400">Location:</span>
                    <span className="text-white">{existingProfile.area}, {existingProfile.city}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Budget:</span>
                    <span className="text-green-400">PKR {existingProfile.budget_PKR?.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Role:</span>
                    <span className="text-purple-400 capitalize">{existingProfile.role}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Sleep Schedule:</span>
                    <span className="text-cyan-400">{existingProfile.sleep_schedule}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Cleanliness:</span>
                    <span className="text-cyan-400">{existingProfile.cleanliness}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-400">Food Preference:</span>
                    <span className="text-cyan-400">{existingProfile.food_pref}</span>
                  </div>
                </div>
              </div>
            )}

            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <button
                onClick={() => navigate('/')}
                className="px-8 py-3 bg-gradient-to-r from-cyan-600 to-purple-600 text-white rounded-lg hover:from-cyan-700 hover:to-purple-700 transition-colors font-medium"
              >
                🚀 Find Matches
              </button>
              <button
                onClick={handleUpdateProfile}
                className="px-8 py-3 bg-gray-600/20 text-gray-300 border border-gray-600/30 rounded-lg hover:bg-gray-600/30 transition-colors font-medium"
              >
                ✏️ Update Profile
              </button>
            </div>
          </div>
        ) : (
          // User needs to complete profile
          <div className="bg-gradient-to-r from-yellow-900/20 to-orange-900/20 border border-yellow-600/30 rounded-xl p-8 backdrop-blur-sm">
            <div className="text-center mb-8">
              <div className="w-16 h-16 bg-yellow-600/20 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">⚠️</span>
              </div>
              <h3 className="text-2xl font-bold text-yellow-400 mb-2">Complete Your Profile</h3>
              <p className="text-gray-300 max-w-2xl mx-auto">
                To find the perfect roommate matches, we need to know more about you. 
                Choose how you'd like to create your profile:
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
              {/* Form Option */}
              <div 
                onClick={handleFormClick}
                className="bg-gray-900/50 border border-cyan-600/30 rounded-xl p-6 cursor-pointer hover:border-cyan-500/50 hover:bg-gray-900/70 transition-all group"
              >
                <div className="text-center">
                  <div className="w-12 h-12 bg-cyan-600/20 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-cyan-600/30 transition-colors">
                    <span className="text-2xl">📝</span>
                  </div>
                  <h4 className="text-xl font-semibold text-cyan-400 mb-2">Quick Form</h4>
                  <p className="text-gray-400 text-sm mb-4">
                    Fill out a structured form with your preferences and requirements
                  </p>
                  <div className="text-xs text-cyan-300 font-mono">
                    ⚡ Fast & Organized
                  </div>
                </div>
              </div>

              {/* Chat Option */}
              <div 
                onClick={handleChatClick}
                className="bg-gray-900/50 border border-purple-600/30 rounded-xl p-6 cursor-pointer hover:border-purple-500/50 hover:bg-gray-900/70 transition-all group"
              >
                <div className="text-center">
                  <div className="w-12 h-12 bg-purple-600/20 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-purple-600/30 transition-colors">
                    <span className="text-2xl">💬</span>
                  </div>
                  <h4 className="text-xl font-semibold text-purple-400 mb-2">AI Chat</h4>
                  <p className="text-gray-400 text-sm mb-4">
                    Have a conversation with our AI to build your profile naturally
                  </p>
                  <div className="text-xs text-purple-300 font-mono">
                    🤖 Coming Soon
                  </div>
                </div>
              </div>
            </div>

            <div className="text-center">
              <button
                onClick={handleSkip}
                className="px-6 py-2 text-gray-400 hover:text-gray-300 transition-colors text-sm underline"
              >
                Skip for now (Limited access)
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default ProfileAlert