"""
Comprehensive test suite for the multi-agent system
Tests all agents, coordination, and error handling
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
import os
import sys

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.core.base_agent import BaseAgent, AgentResult, AgentStatus, AgentPriority
from agents.core.agent_coordinator import AgentCoordinator, WorkflowStatus
from agents.specialized.profile_analyzer import ProfileAnalyzerAgent
from agents.specialized.match_optimizer import MatchOptimizerAgent
from agents.specialized.security_agent import SecurityAgent

class TestBaseAgent:
    """Test cases for BaseAgent"""
    
    @pytest.fixture
    def mock_agent(self):
        """Create a mock agent for testing"""
        class MockAgent(BaseAgent):
            def __init__(self):
                super().__init__("MockAgent", AgentPriority.MEDIUM)
                self.execution_count = 0
            
            async def execute(self, input_data):
                self.execution_count += 1
                return AgentResult(
                    success=True,
                    data={"execution_count": self.execution_count},
                    agent_name=self.name
                )
            
            def validate_input(self, input_data):
                return "test_data" in input_data
        
        return MockAgent()
    
    def test_agent_initialization(self, mock_agent):
        """Test agent initialization"""
        assert mock_agent.name == "MockAgent"
        assert mock_agent.priority == AgentPriority.MEDIUM
        assert mock_agent.status == AgentStatus.IDLE
        assert mock_agent.execution_history == []
    
    def test_input_validation(self, mock_agent):
        """Test input validation"""
        valid_input = {"test_data": "value"}
        invalid_input = {"wrong_key": "value"}
        
        assert mock_agent.validate_input(valid_input) == True
        assert mock_agent.validate_input(invalid_input) == False
    
    @pytest.mark.asyncio
    async def test_successful_execution(self, mock_agent):
        """Test successful agent execution"""
        input_data = {"test_data": "value"}
        result = await mock_agent.run(input_data)
        
        assert result.success == True
        assert result.data["execution_count"] == 1
        assert result.agent_name == "MockAgent"
        assert mock_agent.status == AgentStatus.COMPLETED
        assert len(mock_agent.execution_history) == 1
    
    @pytest.mark.asyncio
    async def test_failed_execution_invalid_input(self, mock_agent):
        """Test execution with invalid input"""
        input_data = {"wrong_key": "value"}
        result = await mock_agent.run(input_data)
        
        assert result.success == False
        assert "Invalid input data" in result.error
        assert mock_agent.status == AgentStatus.FAILED
    
    @pytest.mark.asyncio
    async def test_retry_mechanism(self, mock_agent):
        """Test retry mechanism"""
        # Mock the execute method to fail first, then succeed
        original_execute = mock_agent.execute
        
        async def failing_execute(input_data):
            if mock_agent.execution_count < 2:
                mock_agent.execution_count += 1
                raise Exception("Temporary failure")
            return AgentResult(success=True, data={"retry_success": True})
        
        mock_agent.execute = failing_execute
        
        input_data = {"test_data": "value"}
        result = await mock_agent.run(input_data)
        
        assert result.success == True
        assert result.data["retry_success"] == True
    
    def test_agent_status(self, mock_agent):
        """Test agent status reporting"""
        status = mock_agent.get_status()
        
        assert status["name"] == "MockAgent"
        assert status["status"] == AgentStatus.IDLE.value
        assert status["priority"] == AgentPriority.MEDIUM.value
        assert status["execution_count"] == 0
        assert status["success_rate"] == 0.0
    
    def test_agent_reset(self, mock_agent):
        """Test agent reset functionality"""
        mock_agent.status = AgentStatus.COMPLETED
        mock_agent.execution_history = [AgentResult(success=True)]
        
        mock_agent.reset()
        
        assert mock_agent.status == AgentStatus.IDLE
        assert mock_agent.execution_history == []

class TestAgentCoordinator:
    """Test cases for AgentCoordinator"""
    
    @pytest.fixture
    def coordinator(self):
        """Create a coordinator for testing"""
        return AgentCoordinator()
    
    @pytest.fixture
    def mock_agents(self):
        """Create mock agents for testing"""
        agents = {}
        
        for name in ["Agent1", "Agent2", "Agent3"]:
            class MockAgent(BaseAgent):
                def __init__(self, agent_name):
                    super().__init__(agent_name, AgentPriority.MEDIUM)
                
                async def execute(self, input_data):
                    return AgentResult(
                        success=True,
                        data={f"{self.name}_result": "success"},
                        agent_name=self.name
                    )
                
                def validate_input(self, input_data):
                    return True
            
            agents[name] = MockAgent(name)
        
        return agents
    
    def test_agent_registration(self, coordinator, mock_agents):
        """Test agent registration"""
        for name, agent in mock_agents.items():
            coordinator.register_agent(agent)
            assert name in coordinator.agents
            assert coordinator.agents[name] == agent
    
    def test_dependency_management(self, coordinator, mock_agents):
        """Test dependency management"""
        coordinator.register_agent(mock_agents["Agent1"])
        coordinator.register_agent(mock_agents["Agent2"])
        
        from agents.core.agent_coordinator import AgentDependency
        dependency = AgentDependency("Agent1", ["result"])
        coordinator.add_dependency("Agent2", dependency)
        
        assert len(coordinator.dependencies["Agent2"]) == 1
        assert coordinator.dependencies["Agent2"][0].agent_name == "Agent1"
    
    @pytest.mark.asyncio
    async def test_parallel_execution(self, coordinator, mock_agents):
        """Test parallel agent execution"""
        for agent in mock_agents.values():
            coordinator.register_agent(agent)
        
        input_data = {"test": "data"}
        results = await coordinator.execute_parallel(["Agent1", "Agent2"], input_data)
        
        assert len(results) == 2
        assert results["Agent1"].success == True
        assert results["Agent2"].success == True
    
    @pytest.mark.asyncio
    async def test_workflow_execution(self, coordinator, mock_agents):
        """Test workflow execution"""
        for agent in mock_agents.values():
            coordinator.register_agent(agent)
        
        workflow_id = "test_workflow"
        agent_configs = [
            {"agent": "Agent1", "dependencies": []},
            {"agent": "Agent2", "dependencies": ["Agent1"]},
            {"agent": "Agent3", "dependencies": ["Agent2"]}
        ]
        
        initial_input = {"test": "data"}
        result = await coordinator.execute_workflow(workflow_id, initial_input, agent_configs)
        
        assert result.success == True
        assert result.workflow_id == workflow_id
        assert len(result.results) == 3
        assert result.status == WorkflowStatus.COMPLETED
    
    def test_topological_sort(self, coordinator):
        """Test topological sorting"""
        graph = {
            "A": ["B", "C"],
            "B": ["D"],
            "C": ["D"],
            "D": []
        }
        
        sorted_order = coordinator._topological_sort(graph)
        assert "D" in sorted_order[-1]  # D should be last (no dependencies)
    
    def test_circular_dependency_detection(self, coordinator):
        """Test circular dependency detection"""
        graph = {
            "A": ["B"],
            "B": ["A"]
        }
        
        with pytest.raises(ValueError, match="Circular dependency"):
            coordinator._topological_sort(graph)

class TestProfileAnalyzerAgent:
    """Test cases for ProfileAnalyzerAgent"""
    
    @pytest.fixture
    def profile_analyzer(self):
        """Create ProfileAnalyzerAgent instance"""
        return ProfileAnalyzerAgent()
    
    @pytest.fixture
    def sample_profile(self):
        """Create sample user profile"""
        return {
            "id": "user123",
            "city": "Karachi",
            "area": "Gulshan",
            "budget_PKR": 50000,
            "smoking_preference": "non_smoker",
            "sleep_schedule": "early_bird",
            "cleanliness_level": "clean",
            "social_level": "moderate",
            "study_habits": "needs_quiet"
        }
    
    def test_input_validation(self, profile_analyzer, sample_profile):
        """Test input validation"""
        valid_input = {"user_profile": sample_profile}
        invalid_input = {"wrong_key": sample_profile}
        
        assert profile_analyzer.validate_input(valid_input) == True
        assert profile_analyzer.validate_input(invalid_input) == False
    
    @pytest.mark.asyncio
    async def test_profile_analysis(self, profile_analyzer, sample_profile):
        """Test profile analysis execution"""
        input_data = {"user_profile": sample_profile}
        result = await profile_analyzer.run(input_data)
        
        assert result.success == True
        assert "lifestyle_profile" in result.data
        assert "compatibility_factors" in result.data
        assert "risk_factors" in result.data
        assert result.data["lifestyle_profile"]["activity_level"] == "low"
    
    @pytest.mark.asyncio
    async def test_lifestyle_analysis(self, profile_analyzer, sample_profile):
        """Test lifestyle analysis"""
        lifestyle = profile_analyzer._analyze_lifestyle(sample_profile)
        
        assert "activity_level" in lifestyle
        assert "social_preference" in lifestyle
        assert "cleanliness_standard" in lifestyle
        assert "compatibility_score" in lifestyle
    
    def test_compatibility_factors(self, profile_analyzer, sample_profile):
        """Test compatibility factor extraction"""
        factors = profile_analyzer._extract_compatibility_factors(sample_profile)
        
        assert "primary_factors" in factors
        assert "secondary_factors" in factors
        assert "weighted_factors" in factors
        assert "smoking_preference" in factors["weighted_factors"]

class TestMatchOptimizerAgent:
    """Test cases for MatchOptimizerAgent"""
    
    @pytest.fixture
    def match_optimizer(self):
        """Create MatchOptimizerAgent instance"""
        return MatchOptimizerAgent()
    
    @pytest.fixture
    def sample_user_profile(self):
        """Create sample user profile"""
        return {
            "id": "user123",
            "city": "Karachi",
            "budget_PKR": 50000,
            "smoking_preference": "non_smoker",
            "sleep_schedule": "early_bird",
            "cleanliness_level": "clean",
            "social_level": "moderate"
        }
    
    @pytest.fixture
    def sample_matches(self):
        """Create sample potential matches"""
        return [
            {
                "id": "match1",
                "city": "Karachi",
                "budget_PKR": 45000,
                "smoking_preference": "non_smoker",
                "sleep_schedule": "early_bird",
                "cleanliness_level": "clean",
                "social_level": "moderate"
            },
            {
                "id": "match2",
                "city": "Karachi",
                "budget_PKR": 55000,
                "smoking_preference": "smoker",
                "sleep_schedule": "night_owl",
                "cleanliness_level": "messy",
                "social_level": "very_social"
            }
        ]
    
    def test_input_validation(self, match_optimizer, sample_user_profile, sample_matches):
        """Test input validation"""
        valid_input = {
            "user_profile": sample_user_profile,
            "potential_matches": sample_matches
        }
        invalid_input = {"user_profile": sample_user_profile}
        
        assert match_optimizer.validate_input(valid_input) == True
        assert match_optimizer.validate_input(invalid_input) == False
    
    @pytest.mark.asyncio
    async def test_match_optimization(self, match_optimizer, sample_user_profile, sample_matches):
        """Test match optimization execution"""
        input_data = {
            "user_profile": sample_user_profile,
            "potential_matches": sample_matches
        }
        result = await match_optimizer.run(input_data)
        
        assert result.success == True
        assert "optimized_matches" in result.data
        assert "match_insights" in result.data
        assert "optimization_metrics" in result.data
        assert len(result.data["optimized_matches"]) == 2
    
    def test_smoking_compatibility(self, match_optimizer):
        """Test smoking compatibility calculation"""
        # Perfect match
        assert match_optimizer._calculate_smoking_compatibility("non_smoker", "non_smoker") == 1.0
        
        # Conflict
        assert match_optimizer._calculate_smoking_compatibility("non_smoker", "smoker") == 0.0
        
        # Flexible case
        assert match_optimizer._calculate_smoking_compatibility("flexible", "smoker") == 0.7
    
    def test_budget_compatibility(self, match_optimizer):
        """Test budget compatibility calculation"""
        user_profile = {"budget_PKR": 50000}
        match_profile = {"budget_PKR": 45000}
        
        compatibility = match_optimizer._calculate_budget_compatibility(user_profile, match_profile)
        assert compatibility == 0.9  # 45000/50000
    
    def test_match_ranking(self, match_optimizer, sample_user_profile, sample_matches):
        """Test match ranking"""
        # First match should be better (non-smoker, early bird, clean)
        optimized_matches = match_optimizer._optimize_matches(
            sample_user_profile, sample_matches, {}
        )
        
        assert len(optimized_matches) == 2
        assert optimized_matches[0]["profile"]["id"] == "match1"  # Better match should be first

class TestSecurityAgent:
    """Test cases for SecurityAgent"""
    
    @pytest.fixture
    def security_agent(self):
        """Create SecurityAgent instance"""
        return SecurityAgent()
    
    def test_input_validation(self, security_agent):
        """Test input validation"""
        valid_input = {"action": "validate_api_keys"}
        invalid_input = {"wrong_key": "value"}
        
        assert security_agent.validate_input(valid_input) == True
        assert security_agent.validate_input(invalid_input) == False
    
    @pytest.mark.asyncio
    async def test_api_key_validation(self, security_agent):
        """Test API key validation"""
        input_data = {
            "action": "validate_api_keys",
            "api_keys": ["OPENAI_API_KEY", "GEMINI_API_KEY"]
        }
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test123456789", "GEMINI_API_KEY": "test_key_123456789"}):
            result = await security_agent.run(input_data)
            
            assert result.success == True
            assert "validation_results" in result.data
            assert "security_score" in result.data
            assert "recommendations" in result.data
    
    def test_key_masking(self, security_agent):
        """Test API key masking"""
        long_key = "sk-1234567890123456789012345678901234567890"
        short_key = "sk-123"
        
        masked_long = security_agent._mask_key(long_key)
        masked_short = security_agent._mask_key(short_key)
        
        assert masked_long.startswith("sk-1")
        assert masked_long.endswith("7890")
        assert "*" in masked_long
        assert masked_short == "*" * len(short_key)
    
    def test_security_score_calculation(self, security_agent):
        """Test security score calculation"""
        validation_results = {
            "key1": {"status": "valid"},
            "key2": {"status": "valid"},
            "key3": {"status": "invalid"}
        }
        
        score = security_agent._calculate_security_score(validation_results)
        assert score == 2/3  # 2 valid out of 3 total
    
    def test_security_level_determination(self, security_agent):
        """Test security level determination"""
        assert security_agent._determine_security_level(0.95) == "high"
        assert security_agent._determine_security_level(0.75) == "medium"
        assert security_agent._determine_security_level(0.5) == "low"

class TestIntegration:
    """Integration tests for the multi-agent system"""
    
    @pytest.fixture
    def full_system(self):
        """Create a full multi-agent system for testing"""
        coordinator = AgentCoordinator()
        
        # Register all agents
        coordinator.register_agent(ProfileAnalyzerAgent())
        coordinator.register_agent(MatchOptimizerAgent())
        coordinator.register_agent(SecurityAgent())
        
        return coordinator
    
    @pytest.fixture
    def sample_data(self):
        """Create sample data for integration testing"""
        return {
            "user_profile": {
                "id": "user123",
                "city": "Karachi",
                "area": "Gulshan",
                "budget_PKR": 50000,
                "smoking_preference": "non_smoker",
                "sleep_schedule": "early_bird",
                "cleanliness_level": "clean",
                "social_level": "moderate",
                "study_habits": "needs_quiet"
            },
            "potential_matches": [
                {
                    "id": "match1",
                    "city": "Karachi",
                    "budget_PKR": 45000,
                    "smoking_preference": "non_smoker",
                    "sleep_schedule": "early_bird",
                    "cleanliness_level": "clean",
                    "social_level": "moderate"
                },
                {
                    "id": "match2",
                    "city": "Karachi",
                    "budget_PKR": 55000,
                    "smoking_preference": "smoker",
                    "sleep_schedule": "night_owl",
                    "cleanliness_level": "messy",
                    "social_level": "very_social"
                }
            ]
        }
    
    @pytest.mark.asyncio
    async def test_full_workflow(self, full_system, sample_data):
        """Test complete workflow execution"""
        workflow_id = "test_workflow"
        agent_configs = [
            {"agent": "ProfileAnalyzer", "dependencies": []},
            {"agent": "MatchOptimizer", "dependencies": ["ProfileAnalyzer"]},
            {"agent": "SecurityAgent", "dependencies": []}
        ]
        
        result = await full_system.execute_workflow(
            workflow_id, 
            sample_data, 
            agent_configs
        )
        
        assert result.success == True
        assert result.status == WorkflowStatus.COMPLETED
        assert len(result.results) == 3
        
        # Check that ProfileAnalyzer ran first
        assert result.results["ProfileAnalyzer"].success == True
        
        # Check that MatchOptimizer used ProfileAnalyzer results
        assert result.results["MatchOptimizer"].success == True
        
        # Check that SecurityAgent ran independently
        assert result.results["SecurityAgent"].success == True
    
    @pytest.mark.asyncio
    async def test_parallel_agent_execution(self, full_system, sample_data):
        """Test parallel agent execution"""
        result = await full_system.execute_parallel(
            ["ProfileAnalyzer", "SecurityAgent"],
            sample_data
        )
        
        assert len(result) == 2
        assert result["ProfileAnalyzer"].success == True
        assert result["SecurityAgent"].success == True
    
    def test_system_status(self, full_system):
        """Test system status reporting"""
        status = full_system.get_all_agent_status()
        
        assert "ProfileAnalyzer" in status
        assert "MatchOptimizer" in status
        assert "SecurityAgent" in status
        
        for agent_name, agent_status in status.items():
            assert "name" in agent_status
            assert "status" in agent_status
            assert "success_rate" in agent_status

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])
