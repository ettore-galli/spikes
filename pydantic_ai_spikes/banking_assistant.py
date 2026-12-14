from dataclasses import dataclass
import json
import re
import sys

from pydantic import BaseModel, Field, ValidationError
from pydantic_ai import Agent, Capability, ModelRetry, ModelSettings, NativeOutput, RunContext
from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

from bank_database import DatabaseConn
from asyncio import run


@dataclass
class SupportDependencies:
    customer_id: int
    db: DatabaseConn


class SupportOutput(BaseModel):
    support_advice: str = Field(description="Advice returned to the customer")
    block_card: bool = Field(description="Whether to block the customer's card")
    risk: int = Field(description="Risk level of query", ge=0, le=10)


customer_context = Capability[SupportDependencies](
    id="customer-context",
    description="Who the customer is and what's on their account.",
)


@customer_context.instructions
async def add_customer_name(ctx: RunContext[SupportDependencies]) -> str:
    customer_name = await ctx.deps.db.customer_name(id=ctx.deps.customer_id)
    return f"The customer's name is {customer_name!r}"


@customer_context.tool
async def customer_balance(
    ctx: RunContext[SupportDependencies], include_pending: bool
) -> float:
    """Returns the customer's current account balance."""
    return await ctx.deps.db.customer_balance(
        id=ctx.deps.customer_id,
        include_pending=include_pending,
    )


refunds = Capability[SupportDependencies](
    id="refunds",
    description="Refund eligibility and refund status.",
    # defer_loading=True,
)


@refunds.tool
async def refund_status(ctx: RunContext[SupportDependencies]) -> str:
    """Look up the refund status for the customer's most recent charge."""
    return await ctx.deps.db.refund_status(id=ctx.deps.customer_id)


ollama_provider = OllamaProvider(
    base_url="http://localhost:11434/v1",
    api_key="no-key-needed",
)

main_model = OllamaModel(
    model_name="ministral-3:3b",
    provider=ollama_provider,
)


support_agent = Agent(
    main_model,
    deps_type=SupportDependencies,
    output_type=SupportOutput,
    instructions=(
        "You are a support agent in our bank. "
        "Address the customer by their name when known. "
        "Use the available tools (`customer_balance`, `refund_status`) whenever the user asks "
        "about their balance or refund status instead of guessing. "
        "Set `block_card=True` if the user reports a lost or stolen card, otherwise `False`. "
        "Set `risk` from 0 to 10 based on the request's risk."
    ),
    capabilities=[
        customer_context,
        refunds,
    ],
    retries=3,
    model_settings=ModelSettings(temperature=0.0),
)
def _extract_json_object(raw: str) -> str | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE | re.MULTILINE)
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    return match.group(0) if match else None

@support_agent.output_validator
async def recover_json_output(
    ctx: RunContext[SupportDependencies],
    output: SupportOutput | str,
) -> SupportOutput:
    if isinstance(output, SupportOutput):
        return output

    candidate = _extract_json_object(output)
    
    if candidate:
        try:
            # Normalizza eventuale "True"/"False" Python-style se il modello sbaglia maiuscole
            normalized = re.sub(r"\bTrue\b", "true", candidate)
            normalized = re.sub(r"\bFalse\b", "false", normalized)
            return SupportOutput.model_validate_json(normalized)
        except (ValidationError, json.JSONDecodeError):
            pass

    raise ModelRetry(
        "Your output was not valid JSON matching SupportOutput. "
        "Return ONLY a valid JSON object with keys: "
        "'support_advice' (str), 'block_card' (bool), and 'risk' (int 0..10)."
    )

async def use_banking_agent(question: str, deps: SupportDependencies):
    print("\n")
    print(f"\nQ: {question}")
    result = await support_agent.run(question, deps=deps)
    print("\n")
    print(f"\nA: {result.output}")
    print("\n")


async def main():
    customer_id_raw = input("Customer id: ")
    try:
        customer_id = int(customer_id_raw)
        print(f"CUSTOMER {customer_id_raw}")
    except ValueError as error:
        print(error)
        sys.exit(-1)

    deps = SupportDependencies(customer_id=customer_id, db=DatabaseConn())

    for question in [
        "What is my balance?",
        "I just lost my card!",
        "What is my balance not including pending operations?",
        "Was I refunded for the duplicate charge on my last statement?",
    ]:
        await use_banking_agent(
            question=question,
            deps=deps,
        )


if __name__ == "__main__":
    run(main())
