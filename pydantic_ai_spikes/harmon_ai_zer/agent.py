from fractions import Fraction
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, ModelRetry, NativeOutput, RunContext

from pydantic_ai_spikes.harmon_ai_zer.model import ollama_model

GENERATOR_INSTRUCTIONS = """
You are amusic arrranger
Youare provided a string representing a melody written in lilypond syntax
Your task is to output a reasonable sequence of chords in the output format provided
 
"""

REVIEWER_INSTRUCTIONS = """
Sei un revisore formale e musicale severo.

Controlla la proposta di accompagnamento rispetto a:
1. Una battuta per riga, ogni riga termina con un singolo '|', nessun '\\', '{', '}'.
2. Token nel formato <root><duration>[:<quality>][/bass], con root in {c,cis,d,ees,e,f,fis,g,gis,a,bes,b},
   durate in {1,2,4,8} la cui somma per riga vale 1 battuta intera (es. 1/2 + 1/2 = 1; 1/4 + 1/4 + 1/2 = 1).
3. Qualità ammesse solo :m, :7, :maj7, :m7, :dim, :sus4 attaccate senza spazi.

Se trovi anche un solo errore, imposta approved=False e indica riga per riga cosa correggere.
Se è tutto formalmente valido, imposta approved=True.

DEVI restituire ESCLUSIVAMENTE un oggetto JSON valido, senza markdown, senza commenti, senza testo aggiuntivo.
Il campo "approved" deve essere un booleano (true o false), non una stringa.
Il campo "feedback" deve essere una stringa.

Formato di output richiesto:
{"approved": true, "feedback": "OK"}

oppure

{"approved": false, "feedback": "Specifica degli errori riga per riga"}
"""

Root = Literal["c", "cis", "d", "ees", "e", "f", "fis", "g", "gis", "a", "bes", "b"]
Quality = Literal["m", "7", "maj7", "m7", "dim", "sus4"]
Duration = Literal[1, 2, 4, 8]


class Chord(BaseModel):
    root: Root
    duration: Duration
    quality: Quality | None = None
    bass: Root | None = None


class Bar(BaseModel):
    chords: list[Chord]

    @field_validator("chords")
    def durations_sum_to_one(cls, v):
        total = sum(Fraction(1, c.duration) for c in v)
        if total != 1:
            raise ModelRetry(f"Bar duration sum = {total}, must be 1")
        return v


class Arrangement(BaseModel):
    bars: list[Bar]


class ReviewVerdict(BaseModel):
    approved: bool = Field(
        description="True solo se l'output rispetta tutte le regole formali e le richieste."
    )
    feedback: str = Field(
        description="Elenco puntato di errori specifici e come correggerli. Vuoto se approved=True."
    )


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
)

reviewer_agent = Agent(
    ollama_model,
    output_type=NativeOutput(ReviewVerdict),
    instructions=[REVIEWER_INSTRUCTIONS],
)


def generate_accompainment(melody: str, max_iters: int = 10):
    base_generator_prompt = f"""
                Create a chord guitar accompainment for the following melody: 
                {melody}
                Infer and respect tonality
        """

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

    print(generate_accompainment(melody=melody))
