from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.models.openai import OpenAIChatModel

from pydantic_ai_spikes.ai_extract_info.base import (
    MLX_MODEL_NAME,
    MLX_SERVE_URL,
)

mlx_provider = OpenAIProvider(
    base_url=MLX_SERVE_URL,
    api_key="mlx-serve",
)
mlx_model = OpenAIChatModel(
    model_name=MLX_MODEL_NAME,
    provider=mlx_provider,
)
