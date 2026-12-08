import os
from pydantic_ai import Agent
from pydantic_ai.capabilities import LocalWorkspace, WebSearch
from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai_harness import Advisor, Coder

ollama_provider = OpenAIProvider(
    base_url='http://localhost:11434/v1',
    # Ollama non richiede una chiave reale, ma alcune versioni del client la esigono non vuota
    api_key=os.getenv('OLLAMA_API_KEY', 'ollama'),
)

# Modello principale locale (es. qwen2.5-coder, llama3.3, deepseek-r1, ecc.)
main_model = OpenAIResponsesModel(
    model_name='Qwen30.6bDeterministic:latest',
    provider=ollama_provider,
)

# Opzionale: secondo modello locale per Advisor (100% offline/locale)
advisor_model = OpenAIResponsesModel(
    model_name='qwen3:0.6b',
    provider=ollama_provider,
)

agent = Agent(
    main_model,
    capabilities=[
        LocalWorkspace('.'),  # cartella corrente come workspace locale
        Coder(),  # files, shell, repo context, sub-agents, context management
        WebSearch(),  # richiede comunque accesso a internet e configurazione del tool
        Advisor(advisor_model),  # seconda opinione su modello locale
    ],
)

if __name__ == '__main__':
    agent.to_cli_sync()