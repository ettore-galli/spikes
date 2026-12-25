from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelMessage, ModelSettings, NativeOutput, RunContext
from pydantic_ai.capabilities import ProcessHistory
from pydantic_ai_spikes.ai_extract_info.model_mlx import mlx_model
from pydantic_ai.models.openai import OpenAIChatModel


@dataclass
class AgentDeps:
    locale: str = "it-IT"
    max_words: int | None = None


GENERATOR_INSTRUCTIONS = """
Sei un assistente generico.
Rispondi alle domande in modo conciso e puntuale.
"""


def history_processor(
    ctx: RunContext[AgentDeps],
    messages: list[ModelMessage],
) -> list[ModelMessage]:
    return messages


@dataclass
class ValidationDeps: ...


def create_chat_agent(model: OpenAIChatModel) -> Agent[AgentDeps, str]:
    agent = Agent(
        model,
        output_type=str,
        instructions=[GENERATOR_INSTRUCTIONS],
        model_settings=ModelSettings(temperature=0.2, thinking=True),
        deps_type=AgentDeps,
        capabilities=[ProcessHistory(history_processor)],
    )

    @agent.output_validator
    def check_output(ctx: RunContext[ValidationDeps], output: str) -> str:
        return output


    return agent
