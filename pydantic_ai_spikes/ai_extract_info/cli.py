from typing import Any, Callable

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.pdf_extractor import PdfTextExtractor
from pydantic_ai_spikes.ai_extract_info.telemetry import setup_telemetry
from pydantic_ai_spikes.ai_extract_info.agent import (
    AgentDeps,
    create_json_agent,
    create_text_agent,
)

PROMPT = ">> "


def extract_pdf_data(
    agent: Agent,
    user_input: str,
    console_response: Callable[..., Any],
):
    document = f"data/{user_input}.PDF"
    raw_data = PdfTextExtractor().extract_text_content(document)
    prompt = raw_data
    response = agent.run_sync(user_prompt=prompt, deps=AgentDeps())
    console_response("\n", "-" * 78, "\n", response.output, "\n", "-" * 78, "\n")


def cli_loop(agent: Agent, console_response: Callable[..., Any]):
    while True:
        user_input = str(input(PROMPT))
        extract_pdf_data(
            agent=agent, user_input=user_input, console_response=console_response
        )


if __name__ == "__main__":
    setup_telemetry()

    extract_pdf_data(
        agent=create_json_agent(),
        user_input="2SC1969",
        console_response=print,
    )
