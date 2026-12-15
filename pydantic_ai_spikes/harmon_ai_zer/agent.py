from fractions import Fraction
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelRetry, ModelSettings, NativeOutput, RunContext

from pydantic_ai_spikes.harmon_ai_zer.model import ollama_model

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

REVIEWER_INSTRUCTIONS = """
 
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


class Arrangement(BaseModel):
    bars: list[Bar]

    def __str__(self):
        lines = []
        for bar in self.bars:
            lines.append(str(bar))
        return "|".join(lines)


# class ReviewVerdict(BaseModel):
#     approved: bool = Field(
#         description="True solo se l'output rispetta tutte le regole formali e le richieste."
#     )
#     feedback: str = Field(
#         description="Elenco puntato di errori specifici e come correggerli. Vuoto se approved=True."
#     )


class Chord(BaseModel):
    root: bool = Field(
        description="True solo se l'output rispetta tutte le regole formali e le richieste."
    )
    feedback: str = Field(
        description="Elenco puntato di errori specifici e come correggerli. Vuoto se approved=True."
    )


generator_agent = Agent(
    ollama_model,
    output_type=NativeOutput(Arrangement),
    instructions=[GENERATOR_INSTRUCTIONS],
    retries={"output": 10},
    model_settings=ModelSettings(temperature=0.0)
)

# reviewer_agent = Agent(
#     ollama_model,
#     output_type=NativeOutput(ReviewVerdict),
#     instructions=[REVIEWER_INSTRUCTIONS],
# )


def generate_response(question: str, max_iters: int = 10):
    base_generator_prompt = f"""{question}"""

    last_output = "*"

    generator_prompt = base_generator_prompt

    for _ in range(max_iters):

        generator_attempt = generator_agent.run_sync(generator_prompt)

        last_output = generator_attempt.output

        return last_output

        # review_prompt = (
        #     f"Input Melody:\n{melody}\n\n" f"Generated chords :\n{last_output}"
        # )

        # revision_result = reviewer_agent.run_sync(review_prompt)

        # revision_verdict = revision_result.output

        # if revision_verdict.approved:
        #     return last_output

        # generator_prompt = f"""
        #     lilypond
        #     Correct the following chord section for formal errors
        #     <<
        #     {last_output}
        #     >>

        #     The following errors have been detected:

        #     <<
        #     {revision_verdict.feedback}
        #     >>

        #     Just correct errors, do not alter the chord sequence itself
        #     Output only chirds; no comments, no explaination

        # """

    return last_output


print(__name__)

if __name__ == "__main__":
    melody = "c'4 c'8 c'8 f'2 |e'2 a'2 | c'4 c'8 c'8 f'2 | b'2 c''2"
    question = f"{melody}"

    response = generate_response(question=question)
    print("\n", "-" * 78, "\n", response, "\n", "-" * 78, "\n")
