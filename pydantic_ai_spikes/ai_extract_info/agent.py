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
Sei un estrattore di parametri di transistor. 
Ricevi testo grezzo da datasheet e restituisci solo un oggetto JSON conforme allo schema.

Regole:
- beta: cerca hFE, hfe, β, beta, DC current gain. Se ci sono più valori, scegli quello con condizioni di test più complete. Restituisci solo il numero, senza unità. Se non presente, null.
- ic: cerca Collector Current, Ic max, I_C. Restituisci solo il numero, senza unità. Se non presente, null.
- vce0: cerca VCEO, VCES, Collector-Emitter Voltage. Restituisci solo il numero, senza unità. Se non presente, null.
- Non inventare valori. Non aggiungere spiegazioni. Non usare markdown.

"""


class Transistor(BaseModel):
    beta: float | None = Field(
        default=None,
        description="DC current gain. Look for hFE, hfe, β, beta, DC current gain. "
        "If multiple values exist, pick the one with test conditions. "
        "Return a number only, no units. If not found, null.",
    )
    ic: float | None = Field(
        default=None,
        description="Maximum collector current. Look for Ic max, Collector Current, I_C. "
        "Return the numeric value in mA if the datasheet uses mA, "
        "or in A if it uses A. No units in output. If not found, null.",
    )
    vce0: float | None = Field(
        default=None,
        description="Maximum collector-emitter voltage. Look for VCEO, VCES, "
        "Collector-Emitter Voltage. Return a number only (volts). "
        "If not found, null.",
    )

    @staticmethod
    def nvl(first: Any, second: Any):
        return first if first is not None else second

    def merge(self, other) -> Transistor:
        return Transistor(
            beta=self.nvl(self.beta, other.beta),
            ic=self.nvl(self.ic, other.ic),
            vce0=self.nvl(self.vce0, other.vce0),
        )


def history_processor(
    ctx: RunContext[AgentDeps],
    messages: list[ModelMessage],
) -> list[ModelMessage]:
    return messages


@dataclass
class ValidationDeps: ...


def create_json_agent(model: OpenAIChatModel) -> Agent[AgentDeps, Transistor]:
    agent = Agent(
        model,
        output_type=NativeOutput(Transistor),
        instructions=[GENERATOR_INSTRUCTIONS],
        retries={"output": 5},
        model_settings=ModelSettings(temperature=0.0, thinking=False),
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
        mlx_model,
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
