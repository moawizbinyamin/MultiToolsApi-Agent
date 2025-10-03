"""
Base Agent Class - Foundation for all specialized agents
Implements common functionality, error handling, and logging
"""

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
import json
import traceback
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/agents.log'),
        logging.StreamHandler()
    ]
)

class AgentStatus(Enum):
    """Agent execution status"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"

class AgentPriority(Enum):
    """Agent execution priority"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class AgentResult:
    """Standardized result format for all agents"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: float = 0.0
    metadata: Optional[Dict[str, Any]] = None
    agent_name: str = ""
    timestamp: str = ""

class BaseAgent(ABC):
    """
    Abstract base class for all agents
    Provides common functionality, error handling, and monitoring
    """
    
    def __init__(self, 
                 name: str,
                 priority: AgentPriority = AgentPriority.MEDIUM,
                 max_retries: int = 3,
                 retry_delay: float = 1.0,
                 timeout: float = 30.0):
        self.name = name
        self.priority = priority
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.timeout = timeout
        self.logger = logging.getLogger(f"Agent.{name}")
        self.status = AgentStatus.IDLE
        self.execution_history: List[AgentResult] = []
        
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Execute the agent's main logic
        Must be implemented by all concrete agents
        """
        pass
    
    @abstractmethod
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        Validate input data before execution
        Must be implemented by all concrete agents
        """
        pass
    
    async def run(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Main execution method with error handling, retries, and monitoring
        """
        start_time = time.time()
        
        # Validate input
        if not self.validate_input(input_data):
            error_msg = f"Invalid input data for agent {self.name}"
            self.logger.error(error_msg)
            return AgentResult(
                success=False,
                error=error_msg,
                execution_time=time.time() - start_time,
                agent_name=self.name,
                timestamp=datetime.now().isoformat()
            )
        
        # Execute with retries
        for attempt in range(self.max_retries + 1):
            try:
                self.status = AgentStatus.RUNNING if attempt == 0 else AgentStatus.RETRYING
                self.logger.info(f"Executing {self.name} (attempt {attempt + 1}/{self.max_retries + 1})")
                
                # Execute the agent logic
                result = await asyncio.wait_for(
                    self.execute(input_data),
                    timeout=self.timeout
                )
                
                # Record execution
                result.execution_time = time.time() - start_time
                result.agent_name = self.name
                result.timestamp = datetime.now().isoformat()
                
                self.execution_history.append(result)
                self.status = AgentStatus.COMPLETED if result.success else AgentStatus.FAILED
                
                if result.success:
                    self.logger.info(f"{self.name} completed successfully in {result.execution_time:.2f}s")
                else:
                    self.logger.error(f"{self.name} failed: {result.error}")
                
                return result
                
            except asyncio.TimeoutError:
                error_msg = f"Agent {self.name} timed out after {self.timeout}s"
                self.logger.error(error_msg)
                if attempt < self.max_retries:
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                else:
                    self.status = AgentStatus.FAILED
                    return AgentResult(
                        success=False,
                        error=error_msg,
                        execution_time=time.time() - start_time,
                        agent_name=self.name,
                        timestamp=datetime.now().isoformat()
                    )
                    
            except Exception as e:
                error_msg = f"Agent {self.name} failed with exception: {str(e)}"
                self.logger.error(error_msg)
                self.logger.debug(traceback.format_exc())
                
                if attempt < self.max_retries:
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))
                    continue
                else:
                    self.status = AgentStatus.FAILED
                    return AgentResult(
                        success=False,
                        error=error_msg,
                        execution_time=time.time() - start_time,
                        agent_name=self.name,
                        timestamp=datetime.now().isoformat()
                    )
        
        # This should never be reached, but just in case
        self.status = AgentStatus.FAILED
        return AgentResult(
            success=False,
            error="Maximum retries exceeded",
            execution_time=time.time() - start_time,
            agent_name=self.name,
            timestamp=datetime.now().isoformat()
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and statistics"""
        return {
            "name": self.name,
            "status": self.status.value,
            "priority": self.priority.value,
            "execution_count": len(self.execution_history),
            "success_rate": self._calculate_success_rate(),
            "average_execution_time": self._calculate_avg_execution_time(),
            "last_execution": self.execution_history[-1].timestamp if self.execution_history else None
        }
    
    def _calculate_success_rate(self) -> float:
        """Calculate success rate from execution history"""
        if not self.execution_history:
            return 0.0
        successful = sum(1 for result in self.execution_history if result.success)
        return successful / len(self.execution_history)
    
    def _calculate_avg_execution_time(self) -> float:
        """Calculate average execution time"""
        if not self.execution_history:
            return 0.0
        return sum(result.execution_time for result in self.execution_history) / len(self.execution_history)
    
    def reset(self):
        """Reset agent state"""
        self.status = AgentStatus.IDLE
        self.execution_history.clear()
        self.logger.info(f"Agent {self.name} reset")
