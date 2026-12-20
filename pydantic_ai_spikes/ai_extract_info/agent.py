from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelMessage, ModelSettings, NativeOutput, RunContext
from pydantic_ai.capabilities import ProcessHistory
from pydantic_ai_spikes.ai_extract_info.model import ollama_model


@dataclass
class AgentDeps:
    locale: str = "it-IT"
    max_words: int | None = None


GENERATOR_INSTRUCTIONS = """
Sei un atento lettore di testo estratto da PDF.
Riceverai un testo grezzo
Dovrai estrarrei campi in formato JSON che ti verranno chiesti
 
 
"""


class Transistor(BaseModel):
    beta: float | None
    vcesat: float | None
    icmax: float | None


def history_processor(
    ctx: RunContext[AgentDeps],
    messages: list[ModelMessage],
) -> list[ModelMessage]:
    return messages


@dataclass
class ValidationDeps: ...


def create_json_agent() -> Agent[AgentDeps, str]:
    agent = Agent(
        ollama_model,
        output_type=NativeOutput(Transistor),
        instructions=[GENERATOR_INSTRUCTIONS],
        retries={"output": 5},
        model_settings=ModelSettings(temperature=0.0),
        deps_type=AgentDeps,
        capabilities=[ProcessHistory(history_processor)],
    )

    @agent.output_validator
    def check_output(ctx: RunContext[ValidationDeps], output: Transistor) -> Transistor:
        return output

    @agent.instructions
    def input_preprocessing(ctx: RunContext[AgentDeps]) -> str:
        raw_prompt = (
            ctx.prompt if isinstance(ctx.prompt, str) else str(ctx.prompt or "")
        )
        return raw_prompt.strip()

    return agent


def create_text_agent() -> Agent[AgentDeps, str]:
    agent = Agent(
        ollama_model,
        output_type=str,
        instructions=[GENERATOR_INSTRUCTIONS],
        retries={"output": 5},
        model_settings=ModelSettings(temperature=0.0),
        deps_type=AgentDeps,
        capabilities=[ProcessHistory(history_processor)],
    )

    # 1) Controllo deterministico economico: tag e lunghezza
    @agent.output_validator
    def check_output(ctx: RunContext[ValidationDeps], output: Transistor) -> Transistor:
        return output

    @agent.instructions
    def input_preprocessing(ctx: RunContext[AgentDeps]) -> str:
        raw_prompt = (
            ctx.prompt if isinstance(ctx.prompt, str) else str(ctx.prompt or "")
        )
        return raw_prompt.strip()

    return agent
