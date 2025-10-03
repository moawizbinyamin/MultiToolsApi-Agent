#!/usr/bin/env python3
"""
Test script for the multi-agent system
Tests agent coordination, execution, and error handling
"""

import asyncio
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.core.agent_coordinator import AgentCoordinator
from agents.specialized.profile_analyzer import ProfileAnalyzerAgent
from agents.specialized.match_optimizer import MatchOptimizerAgent
from agents.specialized.security_agent import SecurityAgent

async def test_agent_system():
    """Test the multi-agent system"""
    print("🚀 Testing Multi-Agent System")
    print("=" * 50)
    
    # Initialize coordinator and agents
    coordinator = AgentCoordinator()
    
    profile_analyzer = ProfileAnalyzerAgent()
    match_optimizer = MatchOptimizerAgent()
    security_agent = SecurityAgent()
    
    # Register agents
    coordinator.register_agent(profile_analyzer)
    coordinator.register_agent(match_optimizer)
    coordinator.register_agent(security_agent)
    
    print(f"✅ Registered {len(coordinator.agents)} agents")
    
    # Test 1: Individual agent execution
    print("\n📋 Test 1: Individual Agent Execution")
    print("-" * 30)
    
    # Test Profile Analyzer
    sample_profile = {
        "id": "user123",
        "city": "Karachi",
        "budget_PKR": 50000,
        "smoking_preference": "non_smoker",
        "sleep_schedule": "early_bird",
        "cleanliness_level": "clean",
        "social_level": "moderate"
    }
    
    try:
        result = await profile_analyzer.run({"user_profile": sample_profile})
        print(f"✅ ProfileAnalyzer: {result.success}")
        if result.success:
            print(f"   - Lifestyle analysis: {result.data.get('lifestyle_profile', {}).get('activity_level', 'N/A')}")
            print(f"   - Risk factors: {len(result.data.get('risk_factors', []))}")
    except Exception as e:
        print(f"❌ ProfileAnalyzer failed: {e}")
    
    # Test Security Agent
    try:
        result = await security_agent.run({"action": "validate_api_keys", "api_keys": ["OPENAI_API_KEY"]})
        print(f"✅ SecurityAgent: {result.success}")
        if result.success:
            print(f"   - Security score: {result.data.get('security_score', 'N/A')}")
    except Exception as e:
        print(f"❌ SecurityAgent failed: {e}")
    
    # Test 2: Parallel execution
    print("\n🔄 Test 2: Parallel Agent Execution")
    print("-" * 30)
    
    try:
        results = await coordinator.execute_parallel(
            ["ProfileAnalyzer", "SecurityAgent"],
            {"user_profile": sample_profile}
        )
        
        for agent_name, result in results.items():
            print(f"✅ {agent_name}: {result.success}")
            if result.success:
                print(f"   - Execution time: {result.execution_time:.2f}s")
    except Exception as e:
        print(f"❌ Parallel execution failed: {e}")
    
    # Test 3: Workflow execution
    print("\n🔗 Test 3: Workflow Execution")
    print("-" * 30)
    
    workflow_config = [
        {"agent": "ProfileAnalyzer", "dependencies": []},
        {"agent": "MatchOptimizer", "dependencies": ["ProfileAnalyzer"]}
    ]
    
    workflow_input = {
        "user_profile": sample_profile,
        "potential_matches": [
            {
                "id": "match1",
                "city": "Karachi",
                "budget_PKR": 45000,
                "smoking_preference": "non_smoker",
                "sleep_schedule": "early_bird",
                "cleanliness_level": "clean",
                "social_level": "moderate"
            }
        ]
    }
    
    try:
        workflow_result = await coordinator.execute_workflow(
            "test_workflow",
            workflow_input,
            workflow_config
        )
        
        print(f"✅ Workflow execution: {workflow_result.success}")
        print(f"   - Status: {workflow_result.status.value}")
        print(f"   - Execution time: {workflow_result.execution_time:.2f}s")
        print(f"   - Agents executed: {len(workflow_result.results)}")
        
        for agent_name, result in workflow_result.results.items():
            print(f"   - {agent_name}: {result.success}")
    except Exception as e:
        print(f"❌ Workflow execution failed: {e}")
    
    # Test 4: Agent status monitoring
    print("\n📊 Test 4: Agent Status Monitoring")
    print("-" * 30)
    
    try:
        status = coordinator.get_all_agent_status()
        for agent_name, agent_status in status.items():
            print(f"✅ {agent_name}:")
            print(f"   - Status: {agent_status['status']}")
            print(f"   - Executions: {agent_status['execution_count']}")
            print(f"   - Success rate: {agent_status['success_rate']:.2%}")
            print(f"   - Avg time: {agent_status['average_execution_time']:.2f}s")
    except Exception as e:
        print(f"❌ Status monitoring failed: {e}")
    
    # Test 5: Error handling
    print("\n⚠️  Test 5: Error Handling")
    print("-" * 30)
    
    try:
        # Test with invalid input
        result = await profile_analyzer.run({"invalid": "data"})
        print(f"✅ Error handling: {not result.success}")
        if not result.success:
            print(f"   - Error message: {result.error}")
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
    
    print("\n🎉 Multi-Agent System Test Complete!")
    print("=" * 50)

async def main():
    """Main test function"""
    try:
        await test_agent_system()
    except Exception as e:
        print(f"❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
