from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelMessage, ModelSettings, NativeOutput, RunContext
from pydantic_ai.capabilities import ProcessHistory
from pydantic_ai_spikes.harmon_ai_zer.model import ollama_model


@dataclass
class AgentDeps:
    locale: str = "it-IT"
    max_words: int | None = None


GENERATOR_INSTRUCTIONS = """
    Sei un arrangiatore musicale
    Il genere musicale è pop
    Ricevi in input una melodia in formato gnu lilypond
    Il compito è quello di emettere SOLO la sequenza di accordi di accompagnamento
    Esprimi la duration in frazioni di unità; 1 per intero, 2 per metà, 4 per un quarto, 8 per un ottavo, 16 per un sedicesimo
    La somma delle durate in ciascuna misura deve essere 1
    Emetti lo stesso numero di misure dell'input, ad ESEMPIO se l'input ha 3 misure, emetti 3 misure
    NO commenti
    NO istruzioni
 
"""


Root = Literal["c", "cis", "d", "ees", "e", "f", "fis", "g", "gis", "a", "bes", "b"]
Quality = Literal["m", "7", "maj7", "m7", "dim", "sus4"]
Duration = Literal[1, 2, 4, 8]


class Chord(BaseModel):
    root: Root
    duration: Duration
    quality: Quality | None = None
    bass: Root | None = None

    def __str__(self):
        return f'{self.root.upper()}{self.quality or ""}{"/" + self.bass if self.bass is not None else ""} {self.duration}'


class Bar(BaseModel):
    chords: list[Chord]

    @field_validator("chords")
    def durations_sum_to_one(cls, v):
        total = sum(Fraction(1, c.duration) for c in v)
        if total != 1:
            message = f"Bar duration sum = {total}, must be 1"
            # raise ModelRetry(f"Bar duration sum = {total}, must be 1")
            print(f"Warning: {message}")
        return v

    def __str__(self):
        return "\t".join([str(chord) for chord in self.chords])

    def __repr__(self):
        return str([chord for chord in self.chords])


class Arrangement(BaseModel):
    bars: list[Bar]

    def __str__(self):
        lines = []
        for bar in self.bars:
            lines.append(str(bar))
        return "|".join(lines)


class Chord(BaseModel):
    root: bool = Field(
        description="True solo se l'output rispetta tutte le regole formali e le richieste."
    )
    feedback: str = Field(
        description="Elenco puntato di errori specifici e come correggerli. Vuoto se approved=True."
    )


def history_processor(
    ctx: RunContext[AgentDeps],
    messages: list[ModelMessage],
) -> list[ModelMessage]:
    print(messages[0])
    print(
        f"processing history: {[msg.parts[0].content[:5]+ '...' for msg in messages]}"
    )
    return messages


@dataclass
class ValidationDeps: ...


def create_agent() -> Agent[AgentDeps, str]:
    agent = Agent(
        ollama_model,
        output_type=NativeOutput(Arrangement),
        instructions=[GENERATOR_INSTRUCTIONS],
        retries={"output": 5},
        model_settings=ModelSettings(temperature=0.0),
        deps_type=AgentDeps,
        capabilities=[ProcessHistory(history_processor)],
    )

    # 1) Controllo deterministico economico: tag e lunghezza
    @agent.output_validator
    def check_output(
        ctx: RunContext[ValidationDeps], output: Arrangement
    ) -> Arrangement:
        print(f"Output validator: {repr(output)}")

        return output

    @agent.instructions
    def input_preprocessing(ctx: RunContext[AgentDeps]) -> str:
        raw_prompt = (
            ctx.prompt if isinstance(ctx.prompt, str) else str(ctx.prompt or "")
        )
        print(f"Preprocessing: {raw_prompt}")
        return raw_prompt.strip()

    return agent
