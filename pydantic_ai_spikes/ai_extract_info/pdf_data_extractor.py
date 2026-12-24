from typing import Any, Callable, cast
import pymupdf
from pymupdf import Document, Page

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.base import DOCUMENT_WINDOW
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

    def search_and_merge(current_data: Transistor)->Transistor:
        ...

    for page in document:
        page_number = page.number + 1
        percent: float = 100 * page_number / document.page_count

        raw_text_page: str = page.get_text()

        console_response(
            f"Pag {page_number}/{document.page_count}; length={len(raw_text_page)}",
        )

        response = agent.run_sync(user_prompt=raw_text_page, deps=AgentDeps())

        data = data.merge(response.output)

        console_response(f"intermedio ({percent}%): {data}")

    return data
