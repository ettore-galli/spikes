from pydantic_ai_spikes.ai_extract_info.chat_agent import create_chat_agent
from pydantic_ai_spikes.ai_extract_info.model_ollama import ollama_model
"""
uvicorn pydantic_ai_spikes.ai_extract_info.webchat:app --reload --host 127.0.0.1 --port 8000
"""
agent = create_chat_agent(model=ollama_model)
app = agent.to_web()
