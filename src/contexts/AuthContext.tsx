import React, { createContext, useContext, useEffect, useState } from 'react'
import { csvApi } from '../lib/csvApi'
import { AuthContextType, User } from '../types'

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check for stored user session
    const getStoredSession = () => {
      try {
        const storedUser = localStorage.getItem('nawasheher_user')
        if (storedUser) {
          const userData = JSON.parse(storedUser)
          setUser(userData)
          console.log('✅ Restored user session:', userData.name)
        }
      } catch (error) {
        console.error('❌ Error restoring session:', error)
        localStorage.removeItem('nawasheher_user')
      }
      setLoading(false)
    }

    getStoredSession()
  }, [])

  const handleSignUp = async (email: string, password: string, name: string) => {
    setLoading(true)
    try {
      console.log('🔄 Signing up user:', { email, name })
      
      const response = await csvApi.signup({
        name,
        email,
        password
      })

      if (response.success) {
        console.log('✅ Signup successful:', response.message)
        
        // Auto-login after successful signup
        await handleSignIn(email, password)
      } else {
        throw new Error(response.message || 'Signup failed')
      }
    } catch (error: any) {
      console.error('❌ Signup error:', error)
      throw error
    } finally {
      setLoading(false)
    }
  }

  const handleSignIn = async (email: string, password: string) => {
    setLoading(true)
    try {
      console.log('🔄 Signing in user:', email)
      
      const response = await csvApi.login({
        email,
        password
      })

      if (response.success && response.user) {
        const userData: User = {
          id: response.user.id,
          email: response.user.email,
          name: response.user.name
        }

        setUser(userData)
        
        // Store user session
        localStorage.setItem('nawasheher_user', JSON.stringify(userData))
        
        console.log('✅ Login successful:', userData.name)
      } else {
        throw new Error(response.message || 'Login failed')
      }
    } catch (error: any) {
      console.error('❌ Login error:', error)
      throw error
    } finally {
      setLoading(false)
    }
  }

  const handleSignOut = async () => {
    setLoading(true)
    try {
      console.log('🔄 Signing out user')
      
      // Clear user state
      setUser(null)
      
      // Clear stored session
      localStorage.removeItem('nawasheher_user')
      
      // Clear the skip flag when user logs out
      localStorage.removeItem('userSkippedProfile')
      
      console.log('✅ Logout successful')
    } catch (error: any) {
      console.error('❌ Logout error:', error)
    } finally {
      setLoading(false)
    }
  }

  const value: AuthContextType = {
    user,
    signUp: handleSignUp,
    signIn: handleSignIn,
    signOut: handleSignOut,
    loading
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}