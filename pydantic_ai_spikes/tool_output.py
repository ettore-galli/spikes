from pydantic import BaseModel

from pydantic_ai import Agent, ToolOutput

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


class Fruit(BaseModel):
    name: str
    color: str


class Vehicle(BaseModel):
    """Output to be used when the answer consists in naming and/or describing a vehicle (car, bike, motorbike, truck...)"""

    name: str
    wheels: int


agent = Agent(
    ollama_model,  #'openai:gpt-6.1-sol',
    output_type=[
        ToolOutput(Fruit, name="return_fruit"),
        ToolOutput(Vehicle, name="return_vehicle"),
        str,  # <-- permette risposte testuali se non è né frutto né veicolo
    ],
    instructions=(
        "Whenever possible give a tructured answer using one of the formats provided as output type "
    ),
)

for question in [
    "What is a banana?",
    "name a very fast car?",
    "Why is the sky blue?",
]:
    result = agent.run_sync(question)
    print(repr(result.output))
    # > Fruit(name='banana', color='yellow')
