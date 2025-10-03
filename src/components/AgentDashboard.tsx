import React, { useState, useEffect } from 'react';
import { csvApi } from '../lib/csvApi';

interface AgentStatus {
  name: string;
  status: string;
  priority: number;
  execution_count: number;
  success_rate: number;
  average_execution_time: number;
  last_execution: string | null;
}

interface AgentStatusResponse {
  success: boolean;
  agents: Record<string, AgentStatus>;
  timestamp: string;
}

const AgentDashboard: React.FC = () => {
  const [agentStatus, setAgentStatus] = useState<Record<string, AgentStatus>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  const fetchAgentStatus = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/agents/status');
      const data: AgentStatusResponse = await response.json();
      
      if (data.success) {
        setAgentStatus(data.agents);
        setLastUpdated(data.timestamp);
      } else {
        setError('Failed to fetch agent status');
      }
    } catch (err) {
      setError('Error fetching agent status');
      console.error('Agent status fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAgentStatus();
    
    // Refresh every 5 seconds
    const interval = setInterval(fetchAgentStatus, 5000);
    
    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-500';
      case 'running':
        return 'text-blue-500';
      case 'failed':
        return 'text-red-500';
      case 'retrying':
        return 'text-yellow-500';
      default:
        return 'text-gray-500';
    }
  };

  const getPriorityColor = (priority: number) => {
    switch (priority) {
      case 4: // CRITICAL
        return 'bg-red-100 text-red-800';
      case 3: // HIGH
        return 'bg-orange-100 text-orange-800';
      case 2: // MEDIUM
        return 'bg-yellow-100 text-yellow-800';
      case 1: // LOW
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityLabel = (priority: number) => {
    switch (priority) {
      case 4:
        return 'CRITICAL';
      case 3:
        return 'HIGH';
      case 2:
        return 'MEDIUM';
      case 1:
        return 'LOW';
      default:
        return 'UNKNOWN';
    }
  };

  const formatExecutionTime = (time: number) => {
    return time < 1000 ? `${time.toFixed(0)}ms` : `${(time / 1000).toFixed(2)}s`;
  };

  const formatSuccessRate = (rate: number) => {
    return `${(rate * 100).toFixed(1)}%`;
  };

  if (loading && Object.keys(agentStatus).length === 0) {
    return (
      <div className="bg-gray-900 rounded-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">🤖 Agent Dashboard</h2>
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
          <span className="ml-3 text-gray-400">Loading agent status...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-bold text-white">🤖 Agent Dashboard</h2>
        <div className="flex items-center space-x-4">
          {lastUpdated && (
            <span className="text-sm text-gray-400">
              Last updated: {new Date(lastUpdated).toLocaleTimeString()}
            </span>
          )}
          <button
            onClick={fetchAgentStatus}
            disabled={loading}
            className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-900/50 border border-red-500 rounded text-red-200">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(agentStatus).map(([agentName, status]) => (
          <div key={agentName} className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="flex justify-between items-start mb-3">
              <h3 className="font-semibold text-white">{agentName}</h3>
              <span className={`px-2 py-1 rounded text-xs ${getPriorityColor(status.priority)}`}>
                {getPriorityLabel(status.priority)}
              </span>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-gray-400 text-sm">Status:</span>
                <span className={`text-sm font-medium ${getStatusColor(status.status)}`}>
                  {status.status.toUpperCase()}
                </span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-gray-400 text-sm">Executions:</span>
                <span className="text-white text-sm">{status.execution_count}</span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-gray-400 text-sm">Success Rate:</span>
                <span className="text-white text-sm">{formatSuccessRate(status.success_rate)}</span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-gray-400 text-sm">Avg Time:</span>
                <span className="text-white text-sm">{formatExecutionTime(status.average_execution_time)}</span>
              </div>
              
              {status.last_execution && (
                <div className="flex justify-between items-center">
                  <span className="text-gray-400 text-sm">Last Run:</span>
                  <span className="text-white text-sm">
                    {new Date(status.last_execution).toLocaleTimeString()}
                  </span>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {Object.keys(agentStatus).length === 0 && !loading && (
        <div className="text-center py-8">
          <p className="text-gray-400">No agents found</p>
        </div>
      )}
    </div>
  );
};

export default AgentDashboard;
