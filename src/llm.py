from __future__ import annotations

from crewai import LLM

from .config import AppConfig


def build_llm(config: AppConfig) -> LLM:
    if not config.api_key:
        # 允许在未配置 key 时也能启动 UI（但执行会报错），便于先看界面/结构。
        if config.provider == "deepseek":
            raise ValueError("缺少 DEEPSEEK_API_KEY：请在环境变量或 .env 中配置")
        raise ValueError("缺少 OPENAI_API_KEY：请在环境变量或 .env 中配置")

    # CrewAI 的 LLM 支持 OpenAI 与 OpenAI-compatible。
    return LLM(
        model=config.model,
        api_key=config.api_key,
        base_url=config.base_url,
    )
