---
title: FoodHub Customer Support Chatbot
emoji: 🍔
colorFrom: blue
colorTo: orange
sdk: gradio
sdk_version: 4.16.0
app_file: app.py
pinned: false
license: mit
---

# 🍔 FoodHub Customer Support Chatbot

An AI-powered customer support chatbot for food delivery services, built with LangChain and Gradio.

## Features

- 🤖 **Intelligent Query Handling**: Powered by Groq's Llama-3.3-70b model
- 🔒 **Security First**: Input validation and malicious intent detection
- 📊 **Database Integration**: SQL agent for order information retrieval
- ✅ **Output Guardrails**: Customer-friendly response formatting
- 📞 **Smart Escalation**: Automatic escalation for complex issues

## How to Use

1. Type your question in the chat interface
2. For specific order queries, provide your Order ID
3. The chatbot will retrieve information and respond politely

## Technology Stack

- **LLM**: Groq (Llama-3.3-70b-versatile)
- **Framework**: LangChain
- **UI**: Gradio
- **Database**: SQLite
- **Deployment**: Hugging Face Spaces

## Environment Variables

Required environment variable:
- `GROQ_API_KEY`: Your Groq API key

## Security

- Input validation against SQL injection
- Malicious intent detection
- Sensitive information filtering  
- Read-only database access

## License

MIT License
