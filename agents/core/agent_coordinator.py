"""
Agent Coordinator - Orchestrates multiple agents for complex workflows
Manages agent execution, dependencies, and result aggregation
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from .base_agent import BaseAgent, AgentResult, AgentPriority, AgentStatus

class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"

@dataclass
class AgentDependency:
    """Represents a dependency between agents"""
    agent_name: str
    required_outputs: List[str]
    optional: bool = False

@dataclass
class WorkflowResult:
    """Result of a complete workflow execution"""
    success: bool
    workflow_id: str
    results: Dict[str, AgentResult]
    execution_time: float
    status: WorkflowStatus
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class AgentCoordinator:
    """
    Coordinates execution of multiple agents with dependency management
    Supports parallel execution, error handling, and result aggregation
    """
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.dependencies: Dict[str, List[AgentDependency]] = {}
        self.logger = logging.getLogger("AgentCoordinator")
        self.active_workflows: Dict[str, WorkflowStatus] = {}
        
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the coordinator"""
        self.agents[agent.name] = agent
        self.dependencies[agent.name] = []
        self.logger.info(f"Registered agent: {agent.name}")
    
    def add_dependency(self, agent_name: str, dependency: AgentDependency):
        """Add a dependency for an agent"""
        if agent_name not in self.dependencies:
            self.dependencies[agent_name] = []
        self.dependencies[agent_name].append(dependency)
        self.logger.info(f"Added dependency: {agent_name} depends on {dependency.agent_name}")
    
    def create_workflow(self, workflow_id: str, agent_configs: List[Dict[str, Any]]) -> str:
        """Create a new workflow with agent configurations"""
        self.active_workflows[workflow_id] = WorkflowStatus.PENDING
        self.logger.info(f"Created workflow: {workflow_id}")
        return workflow_id
    
    async def execute_workflow(self, 
                             workflow_id: str, 
                             initial_input: Dict[str, Any],
                             agent_configs: List[Dict[str, Any]]) -> WorkflowResult:
        """
        Execute a complete workflow with dependency management
        """
        start_time = asyncio.get_event_loop().time()
        self.active_workflows[workflow_id] = WorkflowStatus.RUNNING
        
        try:
            self.logger.info(f"Starting workflow: {workflow_id}")
            
            # Build dependency graph
            dependency_graph = self._build_dependency_graph(agent_configs)
            
            # Execute agents in dependency order
            results = await self._execute_with_dependencies(
                workflow_id, 
                initial_input, 
                dependency_graph
            )
            
            # Determine workflow status
            success_count = sum(1 for result in results.values() if result.success)
            total_count = len(results)
            
            if success_count == total_count:
                status = WorkflowStatus.COMPLETED
            elif success_count > 0:
                status = WorkflowStatus.PARTIAL
            else:
                status = WorkflowStatus.FAILED
            
            execution_time = asyncio.get_event_loop().time() - start_time
            self.active_workflows[workflow_id] = status
            
            workflow_result = WorkflowResult(
                success=status in [WorkflowStatus.COMPLETED, WorkflowStatus.PARTIAL],
                workflow_id=workflow_id,
                results=results,
                execution_time=execution_time,
                status=status
            )
            
            self.logger.info(f"Workflow {workflow_id} completed with status: {status.value}")
            return workflow_result
            
        except Exception as e:
            execution_time = asyncio.get_event_loop().time() - start_time
            self.active_workflows[workflow_id] = WorkflowStatus.FAILED
            
            self.logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            return WorkflowResult(
                success=False,
                workflow_id=workflow_id,
                results={},
                execution_time=execution_time,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _build_dependency_graph(self, agent_configs: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Build dependency graph from agent configurations"""
        graph = {}
        
        for config in agent_configs:
            agent_name = config.get('agent')
            dependencies = config.get('dependencies', [])
            graph[agent_name] = dependencies
            
        return graph
    
    async def _execute_with_dependencies(self, 
                                       workflow_id: str,
                                       initial_input: Dict[str, Any],
                                       dependency_graph: Dict[str, List[str]]) -> Dict[str, AgentResult]:
        """Execute agents respecting dependency order"""
        results = {}
        completed = set()
        
        # Topological sort to determine execution order
        execution_order = self._topological_sort(dependency_graph)
        
        for agent_name in execution_order:
            if agent_name not in self.agents:
                self.logger.error(f"Agent {agent_name} not registered")
                results[agent_name] = AgentResult(
                    success=False,
                    error=f"Agent {agent_name} not registered",
                    agent_name=agent_name
                )
                continue
            
            # Prepare input data
            agent_input = self._prepare_agent_input(initial_input, results, agent_name)
            
            # Execute agent
            agent = self.agents[agent_name]
            result = await agent.run(agent_input)
            results[agent_name] = result
            completed.add(agent_name)
            
            self.logger.info(f"Agent {agent_name} completed with status: {result.success}")
        
        return results
    
    def _topological_sort(self, graph: Dict[str, List[str]]) -> List[str]:
        """Perform topological sort on dependency graph"""
        visited = set()
        temp_visited = set()
        result = []
        
        def visit(node):
            if node in temp_visited:
                raise ValueError(f"Circular dependency detected involving {node}")
            if node in visited:
                return
            
            temp_visited.add(node)
            
            for dependency in graph.get(node, []):
                visit(dependency)
            
            temp_visited.remove(node)
            visited.add(node)
            result.append(node)
        
        for node in graph:
            if node not in visited:
                visit(node)
        
        return result
    
    def _prepare_agent_input(self, 
                           initial_input: Dict[str, Any],
                           results: Dict[str, AgentResult],
                           agent_name: str) -> Dict[str, Any]:
        """Prepare input data for an agent based on dependencies"""
        agent_input = initial_input.copy()
        
        # Add outputs from dependent agents
        for dependency in self.dependencies.get(agent_name, []):
            if dependency.agent_name in results:
                dep_result = results[dependency.agent_name]
                if dep_result.success and dep_result.data:
                    for output_key in dependency.required_outputs:
                        if output_key in dep_result.data:
                            agent_input[f"{dependency.agent_name}_{output_key}"] = dep_result.data[output_key]
        
        return agent_input
    
    async def execute_parallel(self, 
                             agent_names: List[str],
                             input_data: Dict[str, Any]) -> Dict[str, AgentResult]:
        """Execute multiple agents in parallel"""
        self.logger.info(f"Executing agents in parallel: {agent_names}")
        
        tasks = []
        for agent_name in agent_names:
            if agent_name in self.agents:
                agent = self.agents[agent_name]
                task = agent.run(input_data)
                tasks.append((agent_name, task))
            else:
                self.logger.error(f"Agent {agent_name} not registered")
        
        # Execute all tasks in parallel
        results = {}
        completed_tasks = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)
        
        for i, (agent_name, _) in enumerate(tasks):
            result = completed_tasks[i]
            if isinstance(result, Exception):
                results[agent_name] = AgentResult(
                    success=False,
                    error=str(result),
                    agent_name=agent_name
                )
            else:
                results[agent_name] = result
        
        return results
    
    def get_agent_status(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific agent"""
        if agent_name in self.agents:
            return self.agents[agent_name].get_status()
        return None
    
    def get_all_agent_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all registered agents"""
        return {name: agent.get_status() for name, agent in self.agents.items()}
    
    def get_workflow_status(self, workflow_id: str) -> Optional[WorkflowStatus]:
        """Get status of a specific workflow"""
        return self.active_workflows.get(workflow_id)
    
    def reset_agent(self, agent_name: str):
        """Reset a specific agent"""
        if agent_name in self.agents:
            self.agents[agent_name].reset()
            self.logger.info(f"Reset agent: {agent_name}")
    
    def reset_all_agents(self):
        """Reset all registered agents"""
        for agent in self.agents.values():
            agent.reset()
        self.logger.info("Reset all agents")
