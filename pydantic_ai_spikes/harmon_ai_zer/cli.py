from fractions import Fraction
from typing import Any, Callable, Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelRetry, ModelSettings, NativeOutput, RunContext

from pydantic_ai_spikes.harmon_ai_zer.agent import AgentDeps, create_agent
from pydantic_ai_spikes.harmon_ai_zer.model import ollama_model

PROMPT = ">> "


def cli_loop(agent: Agent, console_response: Callable[..., Any]):
    while True:
        user_input = str(input(PROMPT))
        response = agent.run_sync(user_input, deps=AgentDeps())
        console_response("\n", "-" * 78, "\n", response.output, "\n", "-" * 78, "\n")


if __name__ == "__main__":
    print("Example: \n c'4 c'8 c'8 f'2 |e'2 a'2 | c'4 c'8 c'8 f'2 | b'2 c''2")
    cli_loop(agent=create_agent(), console_response=print)
