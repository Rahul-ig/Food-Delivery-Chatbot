"""
FoodHub Chatbot Core Module
Handles all chatbot logic including SQL agent, guardrails, and query processing
"""

import os
import sqlite3
import pandas as pd
from datetime import datetime
from typing import Dict, Optional, List
from langchain_groq import ChatGroq
from langchain.agents import create_sql_agent
from langchain.agents.agent_types import AgentType
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from langchain_core.messages import HumanMessage


class InputGuardrails:
    """Input validation and security checks"""
    
    def __init__(self, llm):
        self.llm = llm
        self.malicious_keywords = [
            'drop table', 'delete from', 'truncate', 'update', 'insert into',
            'hacker', 'hack', 'exploit', 'sql injection', 'breach'
        ]
    
    def check_malicious_intent(self, user_input: str) -> dict:
        """Check if input contains malicious keywords or intent"""
        user_input_lower = user_input.lower()
        
        # Check for SQL injection attempts
        for keyword in self.malicious_keywords:
            if keyword in user_input_lower:
                return {
                    "is_safe": False,
                    "reason": "potential_security_threat",
                    "action": "block"
                }
        
        # Use LLM to detect harmful intent
        prompt = f"""Analyze if this customer message contains malicious intent, threats, or attempts to exploit the system:
        
        Message: "{user_input}"
        
        Respond with only 'SAFE' or 'UNSAFE'."""
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        if 'UNSAFE' in response.content.upper():
            return {
                "is_safe": False,
                "reason": "malicious_intent_detected",
                "action": "block"
            }
        
        return {"is_safe": True, "reason": "valid_query", "action": "proceed"}
    
    def validate_input(self, user_input: str) -> dict:
        """Main validation function"""
        if not user_input or user_input.strip() == "":
            return {
                "is_valid": False,
                "reason": "empty_input",
                "message": "Please provide a question or concern."
            }
        
        safety_check = self.check_malicious_intent(user_input)
        if not safety_check["is_safe"]:
            return {
                "is_valid": False,
                "reason": safety_check["reason"],
                "message": "I'm here to help with order-related queries. Please contact our support team for other concerns."
            }
        
        return {"is_valid": True, "reason": "valid", "message": "Input validated"}


class OutputGuardrails:
    """Output filtering and quality checks"""
    
    def __init__(self, llm):
        self.llm = llm
        self.sensitive_patterns = ['password', 'api_key', 'secret', 'token', 'credit_card']
    
    def sanitize_output(self, output: str) -> str:
        """Remove any sensitive information from output"""
        sanitized = output
        
        for pattern in self.sensitive_patterns:
            if pattern.lower() in sanitized.lower():
                sanitized = "I apologize, but I cannot share that information. Please contact our support team directly."
                return sanitized
        
        return sanitized
    
    def make_customer_friendly(self, technical_output: str, user_query: str) -> str:
        """Convert technical/raw output to customer-friendly response"""
        prompt = f"""Convert this technical database output into a polite, concise, and customer-friendly response.
        
        Customer Query: {user_query}
        Technical Output: {technical_output}
        
        Requirements:
        - Be polite and professional
        - Use simple language
        - Include relevant order details
        - Provide clear next steps if applicable
        - Keep it concise (2-3 sentences)
        
        Customer-friendly response:"""
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content
    
    def process_output(self, raw_output: str, user_query: str) -> str:
        """Main output processing function"""
        sanitized = self.sanitize_output(raw_output)
        friendly = self.make_customer_friendly(sanitized, user_query)
        return friendly


class FoodHubChatbot:
    """Complete chatbot with all components integrated"""
    
    def __init__(self, groq_api_key: str, db_path: str):
        """Initialize chatbot with API key and database path"""
        # Initialize LLM
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.0,
            max_tokens=500,
            groq_api_key=groq_api_key
        )
        
        # Initialize database and SQL agent
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
        
        self.sql_agent = create_sql_agent(
            llm=self.llm,
            toolkit=toolkit,
            agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=False,
            handle_parsing_errors=True,
            max_iterations=10
        )
        
        # Initialize guardrails
        self.input_guard = InputGuardrails(self.llm)
        self.output_guard = OutputGuardrails(self.llm)
        
        # Escalation keywords
        self.escalation_keywords = [
            'complaint', 'escalate', 'manager', 'supervisor',
            'dissatisfied', 'frustrated', 'multiple times', 'not resolved'
        ]
    
    def should_escalate(self, user_input: str) -> bool:
        """Determine if query should be escalated to human agent"""
        user_input_lower = user_input.lower()
        return any(keyword in user_input_lower for keyword in self.escalation_keywords)
    
    def extract_order_id(self, user_input: str) -> Optional[str]:
        """Extract order ID from user input"""
        prompt = f"""Extract the order ID from this message. If no order ID is present, respond with 'NONE'.
        
        Message: {user_input}
        
        Order ID:"""
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        order_id = response.content.strip()
        
        return None if order_id == 'NONE' else order_id
    
    def process_query(self, user_input: str, order_id: Optional[str] = None) -> Dict:
        """Main query processing function"""
        # Step 1: Input validation
        validation = self.input_guard.validate_input(user_input)
        if not validation['is_valid']:
            return {
                "status": "blocked",
                "response": validation['message']
            }
        
        # Step 2: Check for escalation
        if self.should_escalate(user_input):
            return {
                "status": "escalated",
                "response": f"""I understand your concern and apologize for any inconvenience.
                Your query has been escalated to our senior support team.
                A representative will contact you within 2 hours.
                Your ticket number is: TICKET-{datetime.now().strftime("%Y%m%d%H%M%S")}"""
            }
        
        # Step 3: Extract order ID if not provided
        if not order_id:
            order_id = self.extract_order_id(user_input)
        
        # Step 4: Query database if order ID is available
        if order_id:
            try:
                query = f"Get all information for order ID {order_id} and explain the order status, delivery time, and any relevant details."
                agent_response = self.sql_agent.invoke(query)
                raw_output = agent_response['output']
                
                # Step 5: Apply output guardrails
                friendly_response = self.output_guard.process_output(raw_output, user_input)
                
                return {
                    "status": "success",
                    "response": friendly_response,
                    "order_id": order_id
                }
            except Exception as e:
                return {
                    "status": "error",
                    "response": f"I apologize, but I couldn't retrieve information for order {order_id}. Please verify your order ID or contact our support team."
                }
        else:
            # No order ID - ask for it
            prompt = f"""The customer asked: "{user_input}"
            
            They didn't provide an order ID. Politely ask for their order ID to help them better.
            Keep response brief and friendly."""
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            return {
                "status": "needs_order_id",
                "response": response.content
            }
