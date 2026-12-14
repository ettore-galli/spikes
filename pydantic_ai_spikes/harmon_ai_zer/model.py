from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

from pydantic_ai_spikes.harmon_ai_zer.base import OLLAMA_SERVER_URL

ollama_provider = OllamaProvider(
    base_url=OLLAMA_SERVER_URL,
    api_key="no-key-needed",
)
ollama_model = OllamaModel(
    model_name="ministral-3:3b",
    provider=ollama_provider,
)