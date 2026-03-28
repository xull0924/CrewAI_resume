from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    provider: str
    api_key: str
    model: str
    base_url: str | None
    app_debug: bool


def load_config() -> AppConfig:
    load_dotenv(override=False)

    # Provider 选择：默认 deepseek（如果给了 key），否则回退 openai。
    # 你也可以显式设置 LLM_PROVIDER=deepseek|openai
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()

    deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    deepseek_model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
    deepseek_base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip() or None

    openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    openai_base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None

    if provider not in {"deepseek", "openai", ""}:
        raise ValueError("LLM_PROVIDER 仅支持 deepseek 或 openai")

    if provider == "openai":
        chosen_provider = "openai"
    elif provider == "deepseek":
        chosen_provider = "deepseek"
    else:
        chosen_provider = "deepseek" if deepseek_api_key else "openai"

    if chosen_provider == "deepseek":
        api_key = deepseek_api_key
        model = deepseek_model
        base_url = deepseek_base_url
    else:
        api_key = openai_api_key
        model = openai_model
        base_url = openai_base_url

    app_debug = os.getenv("APP_DEBUG", "0").strip() in {"1", "true", "True", "yes", "YES"}

    return AppConfig(
        provider=chosen_provider,
        api_key=api_key,
        model=model,
        base_url=base_url,
        app_debug=app_debug,
    )
