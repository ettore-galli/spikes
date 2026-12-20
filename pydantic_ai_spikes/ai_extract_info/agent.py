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
Sei un arrangiatore musicale specializzato in armonizzazione.
Riceverai una melodia suddivisa in battute con formato `Nota(durata_in_quarti)`.

Il tuo compito è proporre una progressione di accordi coerente in stile richiesto.

Regole obbligatorie:
1. Rispetta rigorosamente la tonalità (`Key`) e il numero di battute ricevute.
2. Dai priorità alle note che cadono sui tempi forti (movimento 1 e movimento 3). Le note tra parentesi con durata maggiore devono preferibilmente appartenere all'accordo della battuta.
3. Usa solo sigle accordali standard (es. C, Am, F, G, G7, Dm, Em, C/E, Fmaj7). Niente testo discorsivo.
4. Di default assegna 1 accordo per battuta; usa 2 accordi solo se c'è un cambio melodico netto a metà battuta (es. `F | G`).
5. Mantieni la risoluzione armonica coerente con la chiusura della frase.

Formato di output obbligatorio:
Bar | Accord(i) | Nota breve (max 5 parole)
1 | ... | ...
 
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


def create_json_agent() -> Agent[AgentDeps, str]:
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