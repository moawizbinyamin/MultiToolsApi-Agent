import React, { useState } from 'react'
import { useAuth } from '../contexts/AuthContext'

const LoginPage: React.FC = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isSignUp, setIsSignUp] = useState(false)
  const [name, setName] = useState('')
  const { signIn, signUp, loading } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    
    try {
      if (isSignUp) {
        await signUp(email, password, name)
      } else {
        await signIn(email, password)
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred')
    }
  }

  return (
    <div className="min-h-screen bg-cyber-darker cyber-grid-bg flex items-center justify-center relative overflow-hidden px-4 py-8">
      {/* Scan line effect */}
      <div className="scan-line"></div>
      
      {/* Background effects */}
      <div className="absolute inset-0 bg-neon-glow opacity-20"></div>
      
      {/* Floating geometric shapes - hidden on mobile */}
      <div className="hidden md:block absolute top-20 left-20 w-4 h-4 bg-cyber-primary animate-pulse-neon"></div>
      <div className="hidden md:block absolute top-40 right-32 w-6 h-6 border border-cyber-secondary animate-glow"></div>
      <div className="hidden md:block absolute bottom-32 left-40 w-3 h-3 bg-cyber-accent animate-pulse"></div>
      <div className="hidden md:block absolute bottom-20 right-20 w-5 h-5 border border-cyber-primary rotate-45 animate-glow"></div>

      <div className="cyber-card w-full max-w-md mx-2 sm:mx-4 relative z-10">
        <div className="text-center mb-6 sm:mb-8">
          <h1 className="text-2xl sm:text-3xl md:text-4xl font-black neon-text mb-2 flex items-center justify-center gap-1 sm:gap-2">
            NAWA<span className="pink-neon-text">SHEHER</span>
            <svg className="w-6 h-6 sm:w-7 sm:h-7 md:w-8 md:h-8 text-cyber-primary animate-pulse" fill="currentColor" viewBox="0 0 24 24">
              <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
            </svg>
          </h1>
          <p className="text-cyber-light/70 font-mono text-xs sm:text-sm tracking-wider">
            {isSignUp ? 'JOIN THE MATRIX' : 'ACCESS GRANTED'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 sm:space-y-6">
          {isSignUp && (
            <div>
              <label className="block text-cyber-primary text-xs sm:text-sm font-mono mb-2 uppercase tracking-wider">
                USERNAME
              </label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="cyber-input w-full text-sm sm:text-base"
                placeholder="Enter your alias"
                required
              />
            </div>
          )}

          <div>
            <label className="block text-cyber-primary text-xs sm:text-sm font-mono mb-2 uppercase tracking-wider">
              EMAIL
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="cyber-input w-full text-sm sm:text-base"
              placeholder="user@matrix.com"
              required
            />
          </div>

          <div>
            <label className="block text-cyber-primary text-xs sm:text-sm font-mono mb-2 uppercase tracking-wider">
              PASSWORD
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="cyber-input w-full text-sm sm:text-base"
              placeholder="••••••••"
              required
              minLength={6}
            />
          </div>

          {error && (
            <div className="bg-red-900/30 border border-red-500 text-red-400 p-2 sm:p-3 font-mono text-xs sm:text-sm">
              ERROR: {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="cyber-button w-full disabled:opacity-50 disabled:cursor-not-allowed text-sm sm:text-base py-3 sm:py-3"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <div className="w-4 h-4 border-2 border-cyber-primary border-t-transparent rounded-full animate-spin mr-2"></div>
                <span className="hidden sm:inline">PROCESSING...</span>
                <span className="sm:hidden">LOADING...</span>
              </span>
            ) : (
              isSignUp ? 'CREATE PROFILE' : 'LOGIN'
            )}
          </button>
        </form>

        <div className="mt-4 sm:mt-6 text-center">
          <button
            onClick={() => {
              setIsSignUp(!isSignUp)
              setError('')
            }}
            className="text-cyber-secondary hover:text-cyber-primary transition-colors font-mono text-xs sm:text-sm uppercase tracking-wider"
          >
            {isSignUp ? 'ALREADY HAVE ACCESS?' : 'NEED ACCESS?'}
          </button>
        </div>

        <div className="mt-6 sm:mt-8 pt-4 sm:pt-6 border-t border-cyber-primary/30">
          <p className="text-cyber-light/50 text-xs font-mono text-center">
            NAWASHEHER v2.0.47 | SECURE CONNECTION ESTABLISHED
          </p>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
