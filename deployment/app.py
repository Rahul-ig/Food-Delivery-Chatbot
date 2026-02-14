"""
FoodHub Chatbot - Gradio Web Interface
Deployed on Hugging Face Spaces
"""

import gradio as gr
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.chatbot_core import FoodHubChatbot
from huggingface_hub import hf_hub_download

# Initialize chatbot
def initialize_chatbot():
    """Initialize the chatbot with database"""
    try:
        # Download database from Hugging Face if needed
        groq_api_key = os.environ.get("GROQ_API_KEY")
        
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        # Use local database path (will be uploaded to HF Space)
        db_path = "customer_orders.db"
        
        chatbot = FoodHubChatbot(groq_api_key=groq_api_key, db_path=db_path)
        return chatbot
    except Exception as e:
        print(f"Error initializing chatbot: {e}")
        return None

# Global chatbot instance
chatbot = initialize_chatbot()

def chat_response(message, history):
    """Process user message and return response"""
    if chatbot is None:
        return "❌ Chatbot is not initialized. Please check the configuration."
    
    try:
        result = chatbot.process_query(message)
        
        # Add status indicator
        status_emoji = {
            "success": "✅",
            "blocked": "🚫",
            "escalated": "📞",
            "needs_order_id": "🔍",
            "error": "❌"
        }
        
        emoji = status_emoji.get(result["status"], "💬")
        response = f"{emoji} {result['response']}"
        
        return response
    except Exception as e:
        return f"❌ An error occurred: {str(e)}"

# Custom CSS for better UI
custom_css = """
.gradio-container {
    font-family: 'Arial', sans-serif;
}
.gr-button-primary {
    background-color: #FF6B35 !important;
}
"""

# Create Gradio interface
with gr.Blocks(css=custom_css, theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🍔 FoodHub Customer Support Chatbot
    
    Welcome! I'm here to help you with your food delivery orders.
    
    **I can help you with:**
    - 📍 Order status and tracking
    - ⏰ Delivery time estimates
    - ❌ Order cancellations
    - ℹ️ Order details and information
    
    **Note:** Please provide your Order ID for specific queries.
    """)
    
    chatbot_interface = gr.ChatInterface(
        fn=chat_response,
        examples=[
            "Where is my order?",
            "I want to cancel my order",
            "What is the delivery time for my order?",
            "Can you help me track order ID 12345?"
        ],
        title="",
        description="",
        retry_btn="🔄 Retry",
        undo_btn="↩️ Undo",
        clear_btn="🗑️ Clear",
    )
    
    gr.Markdown("""
    ---
    ### ⚠️ Important Notes:
    - This chatbot uses AI and may occasionally make mistakes
    - For urgent issues, please contact our support team directly
    - Your conversation is secure and not stored
    
    ### 🔒 Security Features:
    - Input validation and malicious intent detection
    - Automatic escalation for complex issues
    - Secure database access with read-only permissions
    """)

# Launch the app
if __name__ == "__main__":
    demo.launch(share=False)
