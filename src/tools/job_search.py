from __future__ import annotations

from typing import List

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class JobSearchInput(BaseModel):
    target_role: str = Field(..., min_length=1, description="求职意向岗位")
    keywords: str = Field(..., min_length=1, description="技能/经历关键词（用于检索）")
    top_k: int = Field(5, ge=1, le=20, description="返回岗位条数")


class JobSearchTool(BaseTool):
    name: str = "job_search_tool"
    description: str = "基于关键词从模拟岗位库检索岗位信息（可替换为真实 API/爬虫）"
    args_schema: type[BaseModel] = JobSearchInput

    def _run(self, target_role: str, keywords: str, top_k: int = 5) -> str:
        # 模拟数据源：后续可替换为 LinkedIn/招聘网站 API 或爬虫。
        dataset = [
            {
                "title": "数据分析师",
                "company": "某互联网公司",
                "keywords": ["SQL", "Python", "Pandas", "A/B 测试", "指标体系"],
                "summary": "负责数据指标体系建设、分析看板与增长实验分析",
            },
            {
                "title": "后端开发工程师（Python）",
                "company": "某 SaaS 公司",
                "keywords": ["Python", "FastAPI", "MySQL", "Redis", "Docker"],
                "summary": "负责 API 设计实现、性能优化与服务稳定性",
            },
            {
                "title": "算法工程师（NLP）",
                "company": "某 AI 创业公司",
                "keywords": ["PyTorch", "Transformers", "RAG", "向量数据库", "评测"],
                "summary": "负责 NLP/LLM 应用落地与迭代评测",
            },
        ]

        query = f"{target_role} {keywords}".lower()
        scored: List[tuple[int, dict]] = []
        for item in dataset:
            hay = " ".join([item["title"], item["company"], item["summary"], " ".join(item["keywords"]) ]).lower()
            score = 0
            for token in set(query.replace("/", " ").replace(",", " ").split()):
                if token and token in hay:
                    score += 1
            scored.append((score, item))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = [it for s, it in scored if s > 0][:top_k]
        if not results:
            return (
                "未找到匹配岗位。建议：\n"
                "1) 放宽岗位名称（如 ‘后端’→‘Python 后端’）\n"
                "2) 将关键词拆分为技术栈/项目/业务域三类再尝试\n"
            )

        lines = ["命中岗位："]
        for idx, r in enumerate(results, start=1):
            lines.append(
                f"{idx}. {r['title']}｜{r['company']}\n"
                f"   核心关键词：{', '.join(r['keywords'])}\n"
                f"   概述：{r['summary']}"
            )
        return "\n".join(lines)
