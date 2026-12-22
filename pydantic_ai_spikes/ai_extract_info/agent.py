from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelMessage, ModelSettings, NativeOutput, RunContext
from pydantic_ai.capabilities import ProcessHistory
from pydantic_ai_spikes.ai_extract_info.model import ollama_model


@dataclass
class AgentDeps:
    locale: str = "it-IT"
    max_words: int | None = None


GENERATOR_INSTRUCTIONS = """
Sei un attento estrattore di dati da testo libero.
Riceverai un testo grezzo
Dovrai estrarrei i campi richiesti dal formato di output, cercandolinel testo.

 
 
"""


class Transistor(BaseModel):
    beta: float | None = Field(
        default=None,
        description="Current gain. May also be referred to as hfe, hFE, β, or beta.",
    )
    vcesat: float | None = Field(
        default=None,
        description="Collector-emitter saturation voltage. May be written as Vce(sat), VCEsat, or Vcesat.",
    )
    icmax: float | None = Field(
        default=None,
        description="Maximum collector current. May be written as Ic(max), ICmax, or Icmax.",
    )

    @staticmethod
    def nvl(first: Any, second: Any):
        return first if first is not None else second

    def merge(self, other) -> Transistor:
        return Transistor(
            beta=self.nvl(self.beta, other.beta),
            vcesat=self.nvl(self.vcesat, other.vcesat),
            icmax=self.nvl(self.icmax, other.icmax),
        )


def history_processor(
    ctx: RunContext[AgentDeps],
    messages: list[ModelMessage],
) -> list[ModelMessage]:
    return messages


@dataclass
class ValidationDeps: ...


def create_json_agent() -> Agent[AgentDeps, Transistor]:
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
