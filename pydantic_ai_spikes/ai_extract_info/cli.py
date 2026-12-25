from datetime import datetime
from typing import Any, Callable

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.pdf_data_extractor import extract_pdf_data
from pydantic_ai_spikes.ai_extract_info.telemetry import setup_telemetry
from pydantic_ai_spikes.ai_extract_info.json_agent import (
    create_json_agent,
)

from pydantic_ai_spikes.ai_extract_info.model_mlx import mlx_model
from pydantic_ai_spikes.ai_extract_info.model_ollama import ollama_model

PROMPT = ">> "


def show_response(
    response: str,
    console_response: Callable[..., Any],
):
    console_response("\n", "-" * 78, "\n", response, "\n", "-" * 78, "\n")


def cli_loop(agent: Agent, console_response: Callable[..., Any]):
    while True:
        user_input = str(input(PROMPT))
        response = extract_pdf_data(
            agent=agent, user_input=user_input, console_response=console_response
        )
        show_response(response=response, console_response=console_response)


if __name__ == "__main__":
    setup_telemetry()
    t0 = datetime.now()
    # user_input = "2SC1969"
    # user_input = "2N3905"
    user_input = "2N3903"
    document = f"data/{user_input}.PDF"
    response = extract_pdf_data(
        agent=create_json_agent(model=ollama_model),
        document=document,
        console_response=print,
    )
    t1 = datetime.now()
    show_response(response=response, console_response=print)
    print(f"Time: {t1-t0}")
