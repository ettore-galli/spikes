from pydantic_ai_spikes.harmon_ai_zer.agent import create_agent

"""
uvicorn pydantic_ai_spikes.harmon_ai_zer.web:app --reload --host 127.0.0.1 --port 8000
"""
agent = create_agent()
app = agent.to_web()
