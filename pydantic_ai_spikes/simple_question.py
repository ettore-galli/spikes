import os

import logfire

from pydantic_ai import Agent
 
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

ollama_provider = OllamaProvider(
    base_url="http://localhost:11434/v1",
    api_key="no-key-needed",
)
ollama_model = OllamaModel(
    model_name="ministral-3:3b",
    provider=ollama_provider,
)

agent = Agent(
    ollama_model,
    instructions=[
        """
        You are general purpose assistant.
        Respond clearly to the questions tou receive.
"""
    ],
)

question = input(">> ")
result = agent.run_sync(question)
print(result.output)
