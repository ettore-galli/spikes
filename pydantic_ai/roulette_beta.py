from pydantic_ai import Agent, ModelRetry, ModelSettings, RunContext, TextOutput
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


roulette_agent = Agent(
    ollama_model,
    deps_type=int,
    output_type=str,
    instructions=(
        "Use the `roulette_wheel` function to see if the "
        "customer has won based on the number they provide."
        'Return  "yay"  if they won,   "booo"   if they lost. '
        "Respond exactly with a single word"
    ),
    model_settings=ModelSettings(temperature=0.0),
    retries=5,
)


@roulette_agent.tool
async def roulette_wheel(ctx: RunContext[int], square: int) -> str:
    """check if the square is a winner"""
    return "winner" if square == ctx.deps else "loser"


# Run the agent
success_number = 18
result = roulette_agent.run_sync("Put my money on square eighteen", deps=success_number)
print(result.output)
# > True

result = roulette_agent.run_sync("I bet five is the winner", deps=success_number)
print(result.output)
# > False
