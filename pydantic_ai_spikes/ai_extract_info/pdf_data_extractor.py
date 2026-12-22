from typing import Any, Callable

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.base import DOCUMENT_WINDOW
from pydantic_ai_spikes.ai_extract_info.pdf_text_extractor import PdfTextExtractor
from pydantic_ai_spikes.ai_extract_info.agent import AgentDeps, Transistor


def legacy_extract_pdf_data(
    agent: Agent,
    user_input: str,
    console_response: Callable[..., Any],
):
    document = f"data/{user_input}.PDF"
    raw_data = PdfTextExtractor().extract_text_content(document)
    prompt = raw_data
    response = agent.run_sync(user_prompt=prompt, deps=AgentDeps())
    console_response("\n", "-" * 78, "\n", response.output, "\n", "-" * 78, "\n")


def extract_pdf_data(
    agent: Agent,
    user_input: str,
    console_response: Callable[..., Any],
) -> Transistor:
    _ = console_response
    
    window = 2000
    overlap = 100

    data = Transistor()

    document = f"data/{user_input}.PDF"
    raw_data = PdfTextExtractor().extract_text_content(document)

    raw_data_size: int = len(raw_data)

    data_start: int = 0
    data_end: int = min(raw_data_size, data_start + window)

    while data_start < raw_data_size:

        chunk = raw_data[data_start:data_end]

        print(
            data_start,
            data_end,
            f"{chunk[:20]}...{chunk[-20:]}",
        )

        response = agent.run_sync(user_prompt=chunk, deps=AgentDeps())

        data = data.merge(response.output)
        print(f"intermedio: {data}")

        data_start = data_start + window - overlap
        data_end: int = min(raw_data_size, data_start + window)

    return data
