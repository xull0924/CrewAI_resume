from __future__ import annotations

from crewai import Agent


def build_agents(*, llm, job_search_tool, resume_lookup_tool) -> dict[str, Agent]:
    job_researcher = Agent(
        role="岗位研究员",
        goal="精准检索并分析目标岗位的核心要求与关键词",
        backstory=(
            "你擅长从招聘信息中提炼硬技能/软技能/业务要求，并用结构化方式输出岗位分析报告。"
        ),
        tools=[job_search_tool],
        llm=llm,
        verbose=True,
    )

    resume_optimizer = Agent(
        role="简历优化师",
        goal="结合岗位要求与用户经历，输出高匹配度的简历 Markdown",
        backstory=(
            "你擅长用 STAR 法则改写项目经历，突出可量化结果，并确保简历内容与岗位关键词高度对齐。"
        ),
        tools=[resume_lookup_tool],
        llm=llm,
        verbose=True,
    )

    mock_interviewer = Agent(
        role="技术面试官",
        goal="基于优化后的简历，生成高质量的模拟面试题及解析",
        backstory=(
            "你擅长围绕候选人经历与岗位要求提出追问，覆盖基础概念、系统设计与项目深挖，并给出评分标准。"
        ),
        tools=[],
        llm=llm,
        verbose=True,
    )

    return {
        "job_researcher": job_researcher,
        "resume_optimizer": resume_optimizer,
        "mock_interviewer": mock_interviewer,
    }
