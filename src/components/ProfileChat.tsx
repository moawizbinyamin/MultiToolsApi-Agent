import React, { useState } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useNavigate } from 'react-router-dom'
import { csvApi } from '../lib/csvApi'

interface ChatMessage {
  id: string;
  text: string;
  sender: 'user' | 'ai';
  timestamp: Date;
}

const ProfileChat: React.FC = () => {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [chatMessage, setChatMessage] = useState('')
  const [chatHistory, setChatHistory] = useState<Array<{role: 'user' | 'agent', message: string}>>([])
  const [chatSessionId, setChatSessionId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const handleChatSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!chatMessage.trim() || !user?.id) return

    setLoading(true)
    const userMessage = chatMessage
    setChatMessage('')
    
    // Add user message to history
    setChatHistory(prev => [...prev, { role: 'user', message: userMessage }])
    
    try {
      const response = await csvApi.chatWithAgent(user.id, userMessage)
      
      // Add agent response to history
      setChatHistory(prev => [...prev, { 
        role: 'agent', 
        message: response.response 
      }])
      
    } catch (error) {
      console.error('Error sending message:', error)
      setChatHistory(prev => [...prev, { 
        role: 'agent', 
        message: 'Sorry, I encountered an error. Please try again.' 
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-cyber-darker cyber-grid-bg relative overflow-hidden px-4 py-8">
      {/* Scan line effect */}
      <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-cyber-primary to-transparent animate-pulse"></div>
      
      {/* Floating geometric shapes */}
      <div className="absolute top-20 left-10 w-4 h-4 border border-cyber-primary rotate-45 animate-spin" style={{ animationDuration: '8s' }}></div>
      <div className="absolute top-40 right-16 w-6 h-6 border-2 border-cyber-secondary rounded-full animate-ping"></div>
      <div className="absolute bottom-32 left-20 w-3 h-3 bg-cyber-accent rotate-45 animate-bounce"></div>
      <div className="absolute bottom-20 right-12 w-5 h-5 border border-cyber-primary transform rotate-12 animate-pulse"></div>

      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-4">
            <h1 className="text-3xl sm:text-4xl font-bold text-cyber-primary font-mono tracking-wider">
              NAWA<span className="pink-neon-text">SHEHER</span>
            </h1>
            <svg className="w-8 h-8 text-cyber-primary animate-pulse" fill="currentColor" viewBox="0 0 24 24">
              <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
            </svg>
          </div>
          <div className="w-full h-px bg-gradient-to-r from-transparent via-cyber-primary to-transparent mb-6"></div>
          <h2 className="text-xl sm:text-2xl font-bold text-cyber-primary mb-2">AI PROFILE ASSISTANT</h2>
          <p className="text-cyber-secondary text-sm">Chat with our AI to create your profile</p>
        </div>

        {/* Chat Container */}
        <div className="cyber-card p-6 sm:p-8 h-[600px] flex flex-col">
          {/* Chat History */}
          <div className="flex-1 overflow-y-auto mb-4 space-y-4">
            {chatHistory.length === 0 ? (
              <div className="text-center py-8">
                <div className="w-16 h-16 mx-auto border-2 border-cyber-primary rounded-full flex items-center justify-center mb-4">
                  <svg className="w-8 h-8 text-cyber-primary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <p className="text-cyber-secondary text-sm">
                  Hi! I'm your AI assistant. I'll help you create your roommate profile by asking a few questions.
                  You can respond in English or Roman Urdu. Let's get started!
                </p>
                <p className="text-cyber-primary text-xs mt-2">
                  Example: "I'm looking for a roommate in Islamabad, my budget is 15k..."
                </p>
              </div>
            ) : (
              chatHistory.map((chat, index) => (
                <div
                  key={index}
                  className={`flex ${chat.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[80%] p-3 rounded-lg ${
                      chat.role === 'user'
                        ? 'bg-gradient-to-r from-cyber-primary to-cyber-secondary text-white'
                        : 'bg-cyber-dark border border-cyber-primary/30 text-cyber-primary'
                    }`}
                  >
                    <p className="text-sm whitespace-pre-wrap">{chat.message}</p>
                  </div>
                </div>
              ))
            )}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-cyber-dark border border-cyber-primary/30 text-cyber-primary p-3 rounded-lg">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-cyber-primary rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-cyber-primary rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-cyber-primary rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    <span className="text-sm">AI is thinking...</span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Chat Input */}
          <form onSubmit={handleChatSubmit} className="flex gap-2">
            <input
              type="text"
              value={chatMessage}
              onChange={(e) => setChatMessage(e.target.value)}
              className="flex-1 p-3 bg-cyber-dark border border-cyber-primary/30 rounded-lg text-cyber-primary focus:border-cyber-primary focus:ring-1 focus:ring-cyber-primary transition-all duration-300"
              placeholder="Type your message here... (English or Roman Urdu)"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !chatMessage.trim()}
              className="cyber-button bg-gradient-to-r from-cyber-primary to-cyber-secondary hover:from-cyber-secondary hover:to-cyber-primary text-white font-bold px-6 py-3 rounded-lg transition-all duration-300 transform hover:scale-105 hover:shadow-lg hover:shadow-cyber-primary/25 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              )}
            </button>
          </form>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-3 mt-6">
          <button
            onClick={() => navigate('/profile')}
            className="flex-1 cyber-button bg-gradient-to-r from-cyber-dark to-cyber-darker border border-cyber-primary/30 text-cyber-primary font-bold py-3 px-6 rounded-lg transition-all duration-300 hover:border-cyber-primary"
          >
            BACK TO OPTIONS
          </button>
          <button
            onClick={() => navigate('/profile/form')}
            className="flex-1 cyber-button bg-gradient-to-r from-cyber-accent to-cyber-secondary hover:from-cyber-secondary hover:to-cyber-accent text-white font-bold py-3 px-6 rounded-lg transition-all duration-300 transform hover:scale-105"
          >
            SWITCH TO FORM
          </button>
        </div>

        {/* Footer */}
        <div className="text-center mt-8">
          <p className="text-cyber-secondary text-xs font-mono">
            NAWASHEHER v2.0.47 | SECURE CONNECTION ESTABLISHED
          </p>
        </div>
      </div>
    </div>
  )
}

export default ProfileChat
