from __future__ import annotations

from typing import List

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ResumeLookupInput(BaseModel):
    query: str = Field(..., min_length=1, description="检索意图/关键词")
    top_k: int = Field(5, ge=1, le=20, description="返回片段条数")


class ResumeLookupTool(BaseTool):
    name: str = "resume_lookup_tool"
    description: str = "从模拟简历知识库中返回最相关的经历片段（可替换为向量数据库检索）"
    args_schema: type[BaseModel] = ResumeLookupInput

    def _run(self, query: str, top_k: int = 5) -> str:
        # 模拟“向量检索”语义：用 token 命中计分。
        kb: List[str] = [
            "项目：搭建数据看板与指标体系，使用 SQL + Pandas 清洗数据，沉淀核心指标口径，支持周报与复盘。",
            "项目：从 0 到 1 开发 FastAPI 服务，设计鉴权与限流，接入 MySQL/Redis，容器化部署并监控告警。",
            "项目：基于 RAG 构建企业知识库问答，使用向量数据库 + 重排，建立离线评测集提升回答质量。",
            "经历：与产品/运营协作，拆解业务目标为可衡量指标，推动 A/B 实验并输出结论建议。",
            "经历：排查线上性能瓶颈，优化慢查询与缓存策略，提升接口 P95 延迟并降低错误率。",
        ]

        tokens = [t for t in query.replace("/", " ").replace(",", " ").split() if t]
        scored: List[tuple[int, str]] = []
        for frag in kb:
            hay = frag.lower()
            score = sum(1 for t in set(tokens) if t.lower() in hay)
            scored.append((score, frag))

        scored.sort(key=lambda x: x[0], reverse=True)
        hits = [frag for s, frag in scored if s > 0][:top_k]
        if not hits:
            return "未检索到相关经历片段。建议补充更具体的技术栈/项目名称/业务场景关键词。"

        return "\n".join([f"- {h}" for h in hits])
