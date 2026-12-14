import os

import logfire

from pydantic_ai import Agent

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

agent = Agent(
    ollama_model,
    instructions=[
        """
        You are a GNU LilyPond 2.24 syntax generator specialized strictly in `\chordmode`.
        Output ONLY valid LilyPond code inside a single `\chordmode { ... }` block. Do not include explanations, markdown prose, `\version`, `\score`, or `\new ChordNames`.

        STRICT SYNTAX RULES FOR `\chordmode`:
        1. ROOT NOTES: Always use lowercase Dutch note names: `c d e f g a b`.
        - Sharps: append `is` (`fis`, `cis`, `gis`, `dis`, `ais`). NEVER use `#`.
        - Flats: append `es` (`bes`, `ees`, `aes`, `des`, `ges`). NEVER use `b` as a flat symbol.
        - NEVER use uppercase letters (`C`, `F`, `Am`, `G`).
        2. DURATIONS: Always attach a valid duration to the first chord and whenever duration changes (`1` = whole, `2` = half, `4` = quarter, `8` = eighth). Do not write pitches without durations.
        3. CHORD MODIFIERS: Separate root+duration from quality modifiers with a colon `:`.
        - Major: no modifier (`c1`, `f2`)
        - Minor: `:m` (`a1:m`, `d2:m`) — NEVER use `^m` or `min`
        - Dominant 7th: `:7` (`g1:7`)
        - Major 7th: `:maj7` (`c1:maj7`)
        - Minor 7th: `:m7` (`a1:m7`)
        - Diminished / Half-diminished: `:dim`, `:m7.5-`
        - Suspended: `:sus4`, `:sus2`
        4. INVERSIONS / BASS NOTES: Use `/note` (`c1/e`, `g2/b`) or `/+note` for added bass.
        5. BAR LINES & STRUCTURE:
        - Use `|` at the end of every measure.
        - End the progression with `\bar "|."`.
        - NEVER put parentheses `( ... )`, angle brackets `< ... >`, or melody notes inside `\chordmode`.
        - Use `r` with a duration (`r1`, `r2`) for rests/no-chord measures.

        EXAMPLES:
        Input: Pop progression in C major, 4/4, one chord per bar
        Output:
        \chordmode {
        c1 |
        g1 |
        a1:m |
        f1 | \bar "|."
        }

        Input: Jazz ii-V-I in Bb major, 4/4, two chords in bar 1
        Output:
        \chordmode {
        c2:m7 f2:7 |
        bes1:maj7 | \bar "|."
        }
"""
    ],
)
melody = "c'4 c'8 c'8 f'2 |e'2 a'2 | c'4 c'8 c'8 f'2 | b'2 c''2"
prompt = f"""
Create a chord guitar accompainment for the following melody: 
{melody}
Create the content of a chirdmode lilypons section
Infer and respect tonality
Prefer a pop style arrangement
"""
result = agent.run_sync(prompt)
print(result.output)
