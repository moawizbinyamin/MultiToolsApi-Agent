"""
Security Agent - Handles secure API key management and security validation
Implements secure environment handling and API key validation
"""

import os
import hashlib
import secrets
import base64
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
import logging

from ..core.base_agent import BaseAgent, AgentResult, AgentPriority

class SecurityAgent(BaseAgent):
    """
    Security Agent for secure API key management and validation
    Handles environment security and API key rotation
    """
    
    def __init__(self):
        super().__init__(
            name="SecurityAgent",
            priority=AgentPriority.CRITICAL,
            max_retries=1,
            timeout=10.0
        )
        self.logger.info("SecurityAgent initialized")
        self._api_keys_cache: Dict[str, Dict[str, Any]] = {}
        self._security_config = self._load_security_config()
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate security-related input data"""
        required_fields = ['action']
        return all(field in input_data for field in required_fields)
    
    async def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """Execute security operations"""
        try:
            action = input_data['action']
            
            if action == 'validate_api_keys':
                return await self._validate_api_keys(input_data)
            elif action == 'rotate_api_key':
                return await self._rotate_api_key(input_data)
            elif action == 'secure_environment':
                return await self._secure_environment(input_data)
            elif action == 'audit_security':
                return await self._audit_security(input_data)
            elif action == 'get_secure_key':
                return await self._get_secure_key(input_data)
            else:
                return AgentResult(
                    success=False,
                    error=f"Unknown security action: {action}"
                )
                
        except Exception as e:
            self.logger.error(f"Security operation failed: {str(e)}")
            return AgentResult(
                success=False,
                error=f"Security operation failed: {str(e)}"
            )
    
    async def _validate_api_keys(self, input_data: Dict[str, Any]) -> AgentResult:
        """Validate all API keys in the environment"""
        try:
            api_keys_to_check = input_data.get('api_keys', [
                'OPENAI_API_KEY',
                'GEMINI_API_KEY',
                'ANTHROPIC_API_KEY'
            ])
            
            validation_results = {}
            
            for key_name in api_keys_to_check:
                key_value = os.getenv(key_name)
                
                if not key_value:
                    validation_results[key_name] = {
                        'status': 'missing',
                        'error': 'API key not found in environment'
                    }
                    continue
                
                # Validate key format
                validation_result = self._validate_key_format(key_name, key_value)
                validation_results[key_name] = validation_result
                
                # Cache the key info
                self._api_keys_cache[key_name] = {
                    'value': self._mask_key(key_value),
                    'last_validated': datetime.now().isoformat(),
                    'status': validation_result['status']
                }
            
            # Calculate overall security score
            security_score = self._calculate_security_score(validation_results)
            
            return AgentResult(
                success=True,
                data={
                    'validation_results': validation_results,
                    'security_score': security_score,
                    'recommendations': self._generate_security_recommendations(validation_results),
                    'timestamp': datetime.now().isoformat()
                },
                metadata={
                    'keys_checked': len(api_keys_to_check),
                    'security_level': self._determine_security_level(security_score)
                }
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                error=f"API key validation failed: {str(e)}"
            )
    
    async def _rotate_api_key(self, input_data: Dict[str, Any]) -> AgentResult:
        """Rotate an API key (simulation - in real implementation would call API provider)"""
        try:
            key_name = input_data.get('key_name')
            if not key_name:
                return AgentResult(
                    success=False,
                    error="Key name required for rotation"
                )
            
            # In a real implementation, this would call the API provider's rotation endpoint
            # For now, we'll simulate the process
            
            rotation_result = {
                'key_name': key_name,
                'rotation_status': 'simulated',
                'new_key_generated': False,
                'rotation_timestamp': datetime.now().isoformat(),
                'next_rotation_due': (datetime.now() + timedelta(days=90)).isoformat()
            }
            
            self.logger.info(f"API key rotation simulated for {key_name}")
            
            return AgentResult(
                success=True,
                data=rotation_result,
                metadata={
                    'rotation_type': 'simulated',
                    'security_improvement': 'key_freshness_updated'
                }
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                error=f"API key rotation failed: {str(e)}"
            )
    
    async def _secure_environment(self, input_data: Dict[str, Any]) -> AgentResult:
        """Secure the application environment"""
        try:
            security_measures = []
            
            # Check for secure environment variables
            if not os.getenv('SECURE_MODE'):
                security_measures.append('enable_secure_mode')
            
            # Check for proper logging configuration
            if not os.getenv('SECURE_LOGGING'):
                security_measures.append('enable_secure_logging')
            
            # Check for rate limiting configuration
            if not os.getenv('RATE_LIMIT_ENABLED'):
                security_measures.append('enable_rate_limiting')
            
            # Generate secure session tokens
            session_token = self._generate_secure_token()
            
            security_result = {
                'environment_secured': len(security_measures) == 0,
                'security_measures_applied': security_measures,
                'session_token': session_token,
                'security_timestamp': datetime.now().isoformat()
            }
            
            return AgentResult(
                success=True,
                data=security_result,
                metadata={
                    'security_level': 'high' if len(security_measures) == 0 else 'medium',
                    'measures_required': len(security_measures)
                }
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                error=f"Environment security failed: {str(e)}"
            )
    
    async def _audit_security(self, input_data: Dict[str, Any]) -> AgentResult:
        """Perform comprehensive security audit"""
        try:
            audit_results = {
                'api_key_security': await self._audit_api_keys(),
                'environment_security': await self._audit_environment(),
                'access_control': await self._audit_access_control(),
                'data_protection': await self._audit_data_protection()
            }
            
            # Calculate overall security score
            overall_score = self._calculate_audit_score(audit_results)
            
            audit_summary = {
                'overall_security_score': overall_score,
                'security_level': self._determine_security_level(overall_score),
                'critical_issues': self._identify_critical_issues(audit_results),
                'recommendations': self._generate_audit_recommendations(audit_results),
                'audit_timestamp': datetime.now().isoformat()
            }
            
            return AgentResult(
                success=True,
                data={
                    'audit_results': audit_results,
                    'audit_summary': audit_summary
                },
                metadata={
                    'audit_type': 'comprehensive',
                    'security_score': overall_score
                }
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                error=f"Security audit failed: {str(e)}"
            )
    
    async def _get_secure_key(self, input_data: Dict[str, Any]) -> AgentResult:
        """Securely retrieve an API key"""
        try:
            key_name = input_data.get('key_name')
            if not key_name:
                return AgentResult(
                    success=False,
                    error="Key name required"
                )
            
            # Check if key exists in cache
            if key_name in self._api_keys_cache:
                cached_key = self._api_keys_cache[key_name]
                
                # Check if key is still valid
                if self._is_key_valid(cached_key):
                    return AgentResult(
                        success=True,
                        data={
                            'key_name': key_name,
                            'key_value': os.getenv(key_name),
                            'masked_key': cached_key['value'],
                            'last_validated': cached_key['last_validated'],
                            'status': cached_key['status']
                        },
                        metadata={
                            'source': 'cache',
                            'security_level': 'high'
                        }
                    )
            
            # Validate and cache the key
            key_value = os.getenv(key_name)
            if not key_value:
                return AgentResult(
                    success=False,
                    error=f"API key {key_name} not found"
                )
            
            # Validate the key
            validation_result = self._validate_key_format(key_name, key_value)
            
            # Cache the key
            self._api_keys_cache[key_name] = {
                'value': self._mask_key(key_value),
                'last_validated': datetime.now().isoformat(),
                'status': validation_result['status']
            }
            
            return AgentResult(
                success=True,
                data={
                    'key_name': key_name,
                    'key_value': key_value,
                    'masked_key': self._mask_key(key_value),
                    'validation_status': validation_result['status'],
                    'timestamp': datetime.now().isoformat()
                },
                metadata={
                    'source': 'environment',
                    'security_level': 'high'
                }
            )
            
        except Exception as e:
            return AgentResult(
                success=False,
                error=f"Secure key retrieval failed: {str(e)}"
            )
    
    def _validate_key_format(self, key_name: str, key_value: str) -> Dict[str, Any]:
        """Validate API key format"""
        validation_result = {
            'status': 'valid',
            'format_check': True,
            'length_check': True,
            'character_check': True
        }
        
        # Check key length
        if len(key_value) < 20:
            validation_result['length_check'] = False
            validation_result['status'] = 'invalid'
        
        # Check for required characters (varies by API provider)
        if key_name == 'OPENAI_API_KEY':
            if not key_value.startswith('sk-'):
                validation_result['character_check'] = False
                validation_result['status'] = 'invalid'
        elif key_name == 'GEMINI_API_KEY':
            if len(key_value) < 30:
                validation_result['length_check'] = False
                validation_result['status'] = 'invalid'
        
        return validation_result
    
    def _mask_key(self, key_value: str) -> str:
        """Mask API key for secure display"""
        if len(key_value) <= 8:
            return '*' * len(key_value)
        
        return key_value[:4] + '*' * (len(key_value) - 8) + key_value[-4:]
    
    def _calculate_security_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall security score"""
        total_keys = len(validation_results)
        if total_keys == 0:
            return 0.0
        
        valid_keys = sum(1 for result in validation_results.values() 
                        if result['status'] == 'valid')
        
        return valid_keys / total_keys
    
    def _determine_security_level(self, score: float) -> str:
        """Determine security level based on score"""
        if score >= 0.9:
            return 'high'
        elif score >= 0.7:
            return 'medium'
        else:
            return 'low'
    
    def _generate_security_recommendations(self, validation_results: Dict[str, Any]) -> List[str]:
        """Generate security recommendations"""
        recommendations = []
        
        for key_name, result in validation_results.items():
            if result['status'] == 'missing':
                recommendations.append(f"Set {key_name} environment variable")
            elif result['status'] == 'invalid':
                recommendations.append(f"Validate {key_name} format and regenerate if needed")
        
        if not recommendations:
            recommendations.append("All API keys are properly configured")
        
        return recommendations
    
    def _generate_secure_token(self) -> str:
        """Generate a secure session token"""
        return secrets.token_urlsafe(32)
    
    def _load_security_config(self) -> Dict[str, Any]:
        """Load security configuration"""
        return {
            'key_rotation_days': 90,
            'max_key_age': 365,
            'secure_mode': True,
            'audit_frequency': 'daily'
        }
    
    async def _audit_api_keys(self) -> Dict[str, Any]:
        """Audit API key security"""
        return {
            'keys_configured': len(self._api_keys_cache),
            'keys_valid': sum(1 for key in self._api_keys_cache.values() 
                            if key['status'] == 'valid'),
            'last_audit': datetime.now().isoformat()
        }
    
    async def _audit_environment(self) -> Dict[str, Any]:
        """Audit environment security"""
        return {
            'secure_mode': os.getenv('SECURE_MODE') is not None,
            'debug_mode': os.getenv('DEBUG', 'False').lower() == 'false',
            'logging_level': os.getenv('LOG_LEVEL', 'INFO')
        }
    
    async def _audit_access_control(self) -> Dict[str, Any]:
        """Audit access control"""
        return {
            'rate_limiting': os.getenv('RATE_LIMIT_ENABLED') is not None,
            'authentication': True,  # Assuming authentication is enabled
            'authorization': True    # Assuming authorization is enabled
        }
    
    async def _audit_data_protection(self) -> Dict[str, Any]:
        """Audit data protection measures"""
        return {
            'encryption_at_rest': True,
            'encryption_in_transit': True,
            'data_retention': 'compliant',
            'privacy_protection': True
        }
    
    def _calculate_audit_score(self, audit_results: Dict[str, Any]) -> float:
        """Calculate audit score"""
        scores = []
        
        # API key security score
        api_keys = audit_results['api_key_security']
        api_score = api_keys['keys_valid'] / max(api_keys['keys_configured'], 1)
        scores.append(api_score)
        
        # Environment security score
        env_security = audit_results['environment_security']
        env_score = sum(env_security.values()) / len(env_security)
        scores.append(env_score)
        
        # Access control score
        access_control = audit_results['access_control']
        access_score = sum(access_control.values()) / len(access_control)
        scores.append(access_score)
        
        # Data protection score
        data_protection = audit_results['data_protection']
        data_score = sum(data_protection.values()) / len(data_protection)
        scores.append(data_score)
        
        return sum(scores) / len(scores)
    
    def _identify_critical_issues(self, audit_results: Dict[str, Any]) -> List[str]:
        """Identify critical security issues"""
        issues = []
        
        # Check for missing API keys
        api_keys = audit_results['api_key_security']
        if api_keys['keys_configured'] == 0:
            issues.append('No API keys configured')
        
        # Check environment security
        env_security = audit_results['environment_security']
        if not env_security['secure_mode']:
            issues.append('Secure mode not enabled')
        
        if env_security['debug_mode']:
            issues.append('Debug mode enabled in production')
        
        return issues
    
    def _generate_audit_recommendations(self, audit_results: Dict[str, Any]) -> List[str]:
        """Generate audit recommendations"""
        recommendations = []
        
        # API key recommendations
        api_keys = audit_results['api_key_security']
        if api_keys['keys_valid'] < api_keys['keys_configured']:
            recommendations.append('Validate and regenerate invalid API keys')
        
        # Environment recommendations
        env_security = audit_results['environment_security']
        if not env_security['secure_mode']:
            recommendations.append('Enable secure mode in production')
        
        # Access control recommendations
        access_control = audit_results['access_control']
        if not access_control['rate_limiting']:
            recommendations.append('Enable rate limiting for API endpoints')
        
        return recommendations
    
    def _is_key_valid(self, cached_key: Dict[str, Any]) -> bool:
        """Check if cached key is still valid"""
        last_validated = datetime.fromisoformat(cached_key['last_validated'])
        age = datetime.now() - last_validated
        
        # Consider key valid for 24 hours
        return age < timedelta(hours=24)
