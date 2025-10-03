from typing import Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from langchain.memory import ConversationBufferWindowMemory
import json
import uuid
import os

class ChatAgent:
    """
    Conversational AI agent for interactive profile creation using Gemini Flash
    """
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.7,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        self.sessions = {}  # Store chat sessions
        self.profile_data = {}  # Store collected profile data
        
    async def process_message(self, message: str, user_id: str, 
                            session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process chat message and generate response
        """
        
        # Create or get session
        if not session_id:
            session_id = str(uuid.uuid4())
            self.sessions[session_id] = ConversationBufferWindowMemory(
                k=10,  # Keep last 10 messages
                return_messages=True
            )
            self.profile_data[session_id] = {
                "user_id": user_id,
                "collected_data": {},
                "missing_fields": [
                    "city", "area", "budget_PKR", "sleep_schedule",
                    "cleanliness", "noise_tolerance", "study_habits",
                    "food_pref", "role"
                ]
            }
        
        # Get session memory
        memory = self.sessions[session_id]
        profile_info = self.profile_data[session_id]
        
        # System prompt for profile collection
        system_prompt = """
        You are a friendly AI assistant helping users create their roommate profile for NawaSheher.
        You can communicate in both English and Roman Urdu (Urdu written in English letters).
        
        Your goal is to collect the following information through natural conversation:
        - City (from: Islamabad, Karachi, Lahore, Faisalabad, Multan, Peshawar, Rawalpindi)
        - Area/Neighborhood
        - Budget in PKR (monthly rent budget)
        - Sleep schedule (Flexible, Early riser, Night owl)
        - Cleanliness preference (Tidy, Average, Messy)
        - Noise tolerance (Quiet, Moderate, Loud ok)
        - Study habits (Late-night study, Online classes, Room study, Library)
        - Food preference (Veg, Non-veg, Flexible)
        - Role (provider - offering space, seeker - looking for space)
        
        Guidelines:
        1. Be conversational and friendly
        2. Ask one or two questions at a time
        3. Accept responses in English or Roman Urdu
        4. Confirm important details
        5. Make the process feel natural and engaging
        6. When you have enough information, offer to create the profile
        
        Current collected data: {collected_data}
        Still need: {missing_fields}
        """
        
        # Update system prompt with current state
        current_system = system_prompt.format(
            collected_data=profile_info["collected_data"],
            missing_fields=profile_info["missing_fields"]
        )
        
        # Prepare messages
        messages = [SystemMessage(content=current_system)]
        
        # Add conversation history
        for msg in memory.chat_memory.messages:
            if isinstance(msg, HumanMessage):
                messages.append(HumanMessage(content=msg.content))
            elif isinstance(msg, AIMessage):
                messages.append(AIMessage(content=msg.content))
        
        # Add current message
        messages.append(HumanMessage(content=message))
        
        # Get AI response
        response = await self.llm.ainvoke(messages)
        
        # Update memory
        memory.save_context(
            {"input": message},
            {"output": response.content}
        )
        
        # Extract and store profile data from conversation
        await self._extract_profile_data(message, session_id)
        
        # Check if profile is complete
        profile_complete = len(profile_info["missing_fields"]) == 0
        
        return {
            "message": response.content,
            "session_id": session_id,
            "profile_complete": profile_complete
        }
    
    async def _extract_profile_data(self, message: str, session_id: str):
        """
        Extract profile data from user messages using AI
        """
        extraction_prompt = """
        Extract profile information from this user message. Look for:
        - City names (Islamabad, Karachi, Lahore, Faisalabad, Multan, Peshawar, Rawalpindi)
        - Area/neighborhood names
        - Budget amounts (numbers followed by k, PKR, etc.)
        - Sleep preferences (early, late, night owl, flexible)
        - Cleanliness preferences (tidy, messy, average)
        - Noise preferences (quiet, loud, moderate)
        - Study habits (library, room, online, late night)
        - Food preferences (veg, non-veg, flexible)
        - Role (provider, seeker, offering, looking for)
        
        Return JSON with extracted data or empty object if nothing found.
        
        User message: "{message}"
        """
        
        messages = [
            SystemMessage(content=extraction_prompt.format(message=message)),
            HumanMessage(content=message)
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            extracted = json.loads(response.content)
            if extracted:
                profile_info = self.profile_data[session_id]
                
                # Update collected data
                for key, value in extracted.items():
                    if key in profile_info["collected_data"] or key in [
                        "city", "area", "budget_PKR", "sleep_schedule",
                        "cleanliness", "noise_tolerance", "study_habits",
                        "food_pref", "role"
                    ]:
                        profile_info["collected_data"][key] = value
                        
                        # Remove from missing fields if found
                        if key in profile_info["missing_fields"]:
                            profile_info["missing_fields"].remove(key)
                            
        except json.JSONDecodeError:
            pass  # No structured data extracted
    
    async def get_profile_from_session(self, user_id: str, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get final profile data from chat session
        """
        if session_id not in self.profile_data:
            return None
            
        profile_info = self.profile_data[session_id]
        
        if profile_info["user_id"] != user_id:
            return None
            
        # Use AI to finalize profile structure
        finalization_prompt = """
        Create a final roommate profile from this collected data.
        Ensure all required fields are present and properly formatted.
        
        Required structure:
        {
            "id": "R-XXX",
            "raw_profile_text": "Natural description",
            "city": "string",
            "area": "string", 
            "budget_PKR": number,
            "sleep_schedule": "string",
            "cleanliness": "string",
            "noise_tolerance": "string",
            "study_habits": "string",
            "food_pref": "string",
            "role": "string",
            "user_id": "string"
        }
        
        Collected data: {collected_data}
        """
        
        messages = [
            SystemMessage(content=finalization_prompt.format(
                collected_data=profile_info["collected_data"]
            )),
            HumanMessage(content="Create the final profile structure")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            final_profile = json.loads(response.content)
            final_profile["user_id"] = user_id
            
            # Generate unique ID if not present
            if "id" not in final_profile:
                final_profile["id"] = f"R-{str(uuid.uuid4())[:8].upper()}"
                
            return final_profile
        except json.JSONDecodeError:
            return None
