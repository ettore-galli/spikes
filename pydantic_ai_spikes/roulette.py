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


def parse_model_answer(text: str) -> bool:
    t = text.strip().lower()
    print("-" * 70)
    print(t)
    print("-" * 70)

    if t in {"true", "1", "yes", "winner", "won", "vinto"}:
        return True
    if t in {"false", "0", "no", "loser", "lost", "perso"}:
        return False
    # Se c'è una frase più lunga, puoi estrarre il segnale o chiedere retry
    if "not a winner" in t or "lost" in t or "loser" in t or "perso" in t:
        return False
    if "winner" in t or "won" in t or "vinto" in t:
        return True
    raise ModelRetry("Rispondi indicando chiaramente se ha vinto o perso.")


roulette_agent = Agent(
    ollama_model,
    deps_type=int,
    output_type=bool, #TextOutput(output_function=parse_model_answer),
    instructions=(
        "Use the `roulette_wheel` function to see if the "
        "customer has won based on the number they provide."
        "Return exactly \"true\" lowercase if they won, exactly \"false\" lowercase if they lost. "
        "Respond exactly with a single word"
    ),
    model_settings=ModelSettings(temperature=0.0),
    retries=5,
)

# @roulette_agent.output_validator
# async def post_process_output(
#     ctx: RunContext[bool],
#     output: bool | str,
# ) -> bool:
#     print(f"\n\nOutput:\n {output} \n\n")

#     if isinstance(output, bool):
#         return output

#     return True if "true" in str(output) else False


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
