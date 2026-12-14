import os

import logfire

from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry, NativeOutput, RunContext

os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:4318"
logfire.configure(send_to_logfire=False)
logfire.instrument_pydantic_ai()
logfire.instrument_httpx(capture_all=True)
#
# TELEMETRY
# docker run --rm -it -p 4318:4318 --name otel-tui ymtdzzz/otel-tui:latest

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

GENERATOR_INSTRUCTIONS = """
Output ONLY chord bars in GNU LilyPond \\chordmode syntax.
Do NOT output \\chordmode, {, }, \\bar, or any backslash commands.
Output one measure per line, ending every line with a single pipe |.

ALLOWED TOKEN FORMAT FOR EACH CHORD:
<root><duration><optional :quality><optional /bass>

1. <root>: ONLY one of: c, cis, d, ees, e, f, fis, g, gis, a, bes, b
   - FORBIDDEN: uppercase letters (C, F, Am), octave marks (' or ,), multiple roots (e:a).
2. <duration>: ONLY one of: 1, 2, 4, 8
   - FORBIDDEN: 3, 5, 6, 7 or missing durations.
   - The sum of durations in each line MUST equal 1 whole note (e.g., 1, or 2 + 2, or 4 + 4 + 2).
3. <optional :quality>: attached IMMEDIATELY to <duration> with NO spaces.
   - ONLY allowed values: :m, :7, :maj7, :m7, :dim, :sus4
   - FORBIDDEN: spaces before colon (NO "a :dim"), ^m, min, maj.
4. <optional /bass>: attached IMMEDIATELY with NO spaces, using the same allowed roots (e.g., /e, /a).
   - FORBIDDEN: octaves like c''/a.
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


class ReviewVerdict(BaseModel):
    approved: bool = Field(
        description="True solo se l'output rispetta tutte le regole formali e le richieste."
    )
    feedback: str = Field(
        description="Elenco puntato di errori specifici e come correggerli. Vuoto se approved=True."
    )


arranger_agent = Agent(
    ollama_model,
    instructions=[REVIEWER_INSTRUCTIONS],
)

reviewer_agent = Agent(
    ollama_model,
    output_type=NativeOutput(ReviewVerdict),
    instructions=[GENERATOR_INSTRUCTIONS],
)


def generate_accompainment(melody: str, max_iters: int = 10):
    base_generator_prompt = f"""
                Create a chord guitar accompainment for the following melody: 
                {melody}
                Create the content of a chirdmode lilypons section
                Infer and respect tonality
                Prefer a pop style arrangement
        """
    last_output = "*"
    
    generator_prompt = base_generator_prompt

    for _ in range(max_iters):

        generator_attempt = arranger_agent.run_sync(generator_prompt)

        last_output = generator_attempt.output

        print("\n", "-" * 78, "\n")
        print("OUTPUT:")
        print(last_output)

        review_prompt = (
            f"Input Melody:\n{melody}\n\n" f"Generated chords :\n{last_output}"
        )

        revision_result = reviewer_agent.run_sync(review_prompt)

        revision_verdict = revision_result.output

        print("\n", "-" * 78, "\n")
        print("REVISIONE:")
        print(revision_verdict.approved)
        print(revision_verdict.feedback)

        if revision_verdict.approved:
            return last_output

        generator_prompt =  f"""
            For your previous output: 
            <<
            {last_output}
            >>

            The following errors have been detected: 
            
            <<
            {revision_verdict.feedback}
            >>

            Rewrite the output keeping the errors detected in count

            Remember that your task is to write the chords part

            Do NOT add any comments in response to the correction, just output the corrected chords

            Remenber that your original task is the following:

            <<
            {base_generator_prompt}
            >>
        """

    return last_output


if __name__ == "__main__":
    melody = "c'4 c'8 c'8 f'2 |e'2 a'2 | c'4 c'8 c'8 f'2 | b'2 c''2"
    # prompt = f"""
    # Create a chord guitar accompainment for the following melody:
    # {melody}
    # Create the content of a chirdmode lilypons section
    # Infer and respect tonality
    # Prefer a pop style arrangement
    # """
    # result = arranger_agent.run_sync(prompt)
    print(generate_accompainment(melody=melody))
