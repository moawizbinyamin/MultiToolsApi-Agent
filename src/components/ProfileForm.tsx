import React, { useState, useEffect, useCallback } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useNavigate } from 'react-router-dom'
import { csvApi, ProfileFormData } from '../lib/csvApi'
import { RoommateProfile } from '../types'

const ProfileForm: React.FC = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    city: '',
    area: '',
    budget_pkr: '',
    sleep_schedule: '',
    cleanliness: '',
    noise_tolerance: '',
    study_habits: '',
    food_pref: '',
    role: '',
    raw_profile_text: ''
  })
  
  const [existingProfile, setExistingProfile] = useState<RoommateProfile | null>(null)
  const [isEditMode, setIsEditMode] = useState(false)
  const [loading, setLoading] = useState(false)
  const [submitLoading, setSubmitLoading] = useState(false)

  const checkExistingProfile = useCallback(async () => {
    if (!user?.id) return

    try {
      const response = await csvApi.getProfile(user.id)
      
      if (response.success && response.profile) {
        const profile = response.profile
        setExistingProfile(profile)
        setIsEditMode(true)
        setFormData({
          city: profile.city || '',
          area: profile.area || '',
          budget_pkr: profile.budget_PKR?.toString() || '',
          sleep_schedule: profile.sleep_schedule || '',
          cleanliness: profile.cleanliness || '',
          noise_tolerance: profile.noise_tolerance || '',
          study_habits: profile.study_habits || '',
          food_pref: profile.food_pref || '',
          role: profile.role || '',
          raw_profile_text: profile.raw_profile_text || ''
        })
      }
    } catch (error) {
      console.error('Error checking existing profile:', error)
    }
  }, [user?.id])

  useEffect(() => {
    checkExistingProfile()
  }, [checkExistingProfile])

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!user?.id) {
      alert('User not authenticated')
      return
    }

    setSubmitLoading(true)
    
    try {
      const profileData: ProfileFormData = {
        city: formData.city,
        area: formData.area,
        budget_pkr: parseInt(formData.budget_pkr) || 0,
        sleep_schedule: formData.sleep_schedule,
        cleanliness: formData.cleanliness,
        noise_tolerance: formData.noise_tolerance,
        study_habits: formData.study_habits,
        food_pref: formData.food_pref,
        role: formData.role,
        raw_profile_text: formData.raw_profile_text
      }

      const response = await csvApi.updateProfile(user.id, profileData)
      
      if (response.success) {
        // Clear the skip flag since profile is now complete
        localStorage.removeItem('userSkippedProfile')
        
        alert(isEditMode ? 'Profile updated successfully!' : 'Profile created successfully!')
        navigate('/')
      } else {
        throw new Error('Failed to save profile')
      }
    } catch (error: any) {
      console.error('Error saving profile:', error)
      alert('Error saving profile: ' + (error.message || 'Unknown error'))
    } finally {
      setSubmitLoading(false)
    }
  }

  const cities = [
    'Lahore', 'Karachi', 'Islamabad', 'Rawalpindi', 'Faisalabad', 
    'Multan', 'Peshawar'
  ]

  const sleepSchedules = ['Early riser', 'Night owl', 'Flexible']
  const cleanlinessOptions = ['Tidy', 'Average', 'Messy']
  const noiseToleranceOptions = ['Quiet', 'Moderate', 'Loud ok']
  const studyHabitsOptions = ['Late-night study', 'Online classes', 'Room study', 'Library']
  const foodPreferences = ['Veg', 'Non-veg', 'Flexible']
  const roles = ['seeker', 'provider']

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
            
            <button
              onClick={() => navigate('/')}
              className="px-4 py-2 bg-gray-600/20 text-gray-400 border border-gray-600/30 rounded-lg hover:bg-gray-600/30 transition-colors text-sm"
            >
              Back to Home
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent mb-4">
            {isEditMode ? 'Update Your Profile' : 'Complete Your Profile'}
          </h2>
          <p className="text-gray-400">
            {isEditMode 
              ? 'Update your information to get better roommate matches'
              : 'Tell us about yourself to find the perfect roommate match'
            }
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-8">
          {/* Basic Information */}
          <div className="bg-gray-900/50 border border-cyan-900/50 rounded-xl p-6 backdrop-blur-sm">
            <h3 className="text-xl font-semibold text-cyan-400 mb-6">Basic Information</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  City *
                </label>
                <select
                  name="city"
                  value={formData.city}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                >
                  <option value="">Select City</option>
                  {cities.map(city => (
                    <option key={city} value={city}>{city}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Area *
                </label>
                <input
                  type="text"
                  name="area"
                  value={formData.area}
                  onChange={handleInputChange}
                  required
                  placeholder="e.g., Gulberg, DHA, F-8"
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Budget (PKR) *
                </label>
                <input
                  type="number"
                  name="budget_pkr"
                  value={formData.budget_pkr}
                  onChange={handleInputChange}
                  required
                  min="5000"
                  max="100000"
                  placeholder="25000"
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Role *
                </label>
                <select
                  name="role"
                  value={formData.role}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                >
                  <option value="">Select Role</option>
                  <option value="seeker">🔍 Seeker (Looking for a place)</option>
                  <option value="provider">🏠 Provider (Have a place to share)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Lifestyle Preferences */}
          <div className="bg-gray-900/50 border border-purple-900/50 rounded-xl p-6 backdrop-blur-sm">
            <h3 className="text-xl font-semibold text-purple-400 mb-6">Lifestyle Preferences</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Sleep Schedule *
                </label>
                <select
                  name="sleep_schedule"
                  value={formData.sleep_schedule}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="">Select Schedule</option>
                  {sleepSchedules.map(schedule => (
                    <option key={schedule} value={schedule}>{schedule}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Cleanliness *
                </label>
                <select
                  name="cleanliness"
                  value={formData.cleanliness}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="">Select Level</option>
                  {cleanlinessOptions.map(option => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Noise Tolerance *
                </label>
                <select
                  name="noise_tolerance"
                  value={formData.noise_tolerance}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="">Select Tolerance</option>
                  {noiseToleranceOptions.map(option => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Study Habits *
                </label>
                <select
                  name="study_habits"
                  value={formData.study_habits}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="">Select Habits</option>
                  {studyHabitsOptions.map(option => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Food Preference *
                </label>
                <select
                  name="food_pref"
                  value={formData.food_pref}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="">Select Preference</option>
                  {foodPreferences.map(option => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Additional Information */}
          <div className="bg-gray-900/50 border border-green-900/50 rounded-xl p-6 backdrop-blur-sm">
            <h3 className="text-xl font-semibold text-green-400 mb-6">Tell Us More</h3>
            
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Additional Information (Optional)
              </label>
              <textarea
                name="raw_profile_text"
                value={formData.raw_profile_text}
                onChange={handleInputChange}
                rows={4}
                placeholder="Tell us more about yourself, your preferences, or any specific requirements..."
                className="w-full px-4 py-3 bg-gray-800/50 border border-gray-600/50 rounded-lg text-white focus:ring-2 focus:ring-green-500 focus:border-transparent resize-none"
              />
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex justify-center space-x-4">
            <button
              type="button"
              onClick={() => navigate('/')}
              className="px-8 py-3 bg-gray-600/20 text-gray-400 border border-gray-600/30 rounded-lg hover:bg-gray-600/30 transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitLoading}
              className="px-8 py-3 bg-gradient-to-r from-cyan-600 to-purple-600 text-white rounded-lg hover:from-cyan-700 hover:to-purple-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {submitLoading 
                ? 'Saving...' 
                : isEditMode 
                  ? 'Update Profile' 
                  : 'Create Profile'
              }
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default ProfileForm