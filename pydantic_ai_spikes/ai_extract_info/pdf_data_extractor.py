from typing import Any, Callable, cast
import pymupdf
from pymupdf import Document, Page

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.base import DOCUMENT_WINDOW
from pydantic_ai_spikes.ai_extract_info.pdf_text_extractor import PdfTextExtractor
from pydantic_ai_spikes.ai_extract_info.agent import AgentDeps, Transistor

BlockType = tuple[float, float, float, float, str, int, int]


def extract_pdf_data(
    agent: Agent,
    document: str,
    console_response: Callable[..., Any],
) -> Transistor:
    _ = console_response

    data = Transistor()
    document: Document = pymupdf.open(document)

    for page in document:

        raw_text_page: str = page.get_text()

        print(
            f"{raw_text_page[:20]}...{raw_text_page[-20:]}",
        )

        response = agent.run_sync(user_prompt=raw_text_page, deps=AgentDeps())

        data = data.merge(response.output)
        print(f"intermedio: {data}")

    return data
