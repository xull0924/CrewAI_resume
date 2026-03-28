from __future__ import annotations

from crewai import Task


def build_tasks(*, agents: dict, target_role: str, keywords: str) -> dict[str, Task]:
    job_analysis = Task(
        description=(
            "你将对用户的求职意向进行岗位研究。\n"
            f"- 求职意向岗位：{target_role}\n"
            f"- 技能/经历关键词：{keywords}\n\n"
            "步骤：\n"
            "1) 调用 job_search_tool 检索岗位（允许模拟数据）。\n"
            "2) 归纳目标岗位的核心要求：硬技能、软技能、业务/行业偏好。\n"
            "3) 输出结构化岗位分析报告，给出匹配建议与关键改进点。"
        ),
        expected_output=(
            "一份岗位分析报告（Markdown）：\n"
            "- 目标岗位画像（岗位名称/公司类型/职责摘要）\n"
            "- 核心关键词列表（不少于 8 个，按优先级排序）\n"
            "- 能力要求拆解（硬技能/软技能/加分项）\n"
            "- 与用户关键词的匹配差距与建议（3-6 条）"
        ),
        agent=agents["job_researcher"],
    )

    resume_optimized = Task(
        description=(
            "你将基于岗位分析报告，优化用户简历为 Markdown。\n"
            "输入：岗位分析报告（上游任务输出）以及用户关键词。\n\n"
            "步骤：\n"
            "1) 阅读岗位分析报告，提取高优先级关键词与要求。\n"
            "2) 调用 resume_lookup_tool，用关键词检索用户经历片段。\n"
            "3) 生成简历 Markdown：包含个人摘要、核心技能、项目经历（STAR）。\n"
            "4) 强化量化成果与行动动词，避免空话，确保与岗位关键词对齐。"
        ),
        expected_output=(
            "优化后的简历 Markdown：\n"
            "- 标题区（姓名/联系方式占位符即可）\n"
            "- 个人摘要（3-5 行）\n"
            "- 核心技能（分组列点，覆盖岗位关键词）\n"
            "- 项目经历（2-4 个，采用 STAR/量化结果）\n"
            "- 关键词对齐说明（列出已覆盖的岗位关键词）"
        ),
        agent=agents["resume_optimizer"],
        context=[job_analysis],
    )

    interview_questions = Task(
        description=(
            "你将扮演技术面试官，基于优化后的简历输出模拟面试题库。\n"
            "步骤：\n"
            "1) 阅读简历，围绕关键项目与技能提出追问。\n"
            "2) 题目覆盖：基础概念、项目深挖、系统设计/工程化、行为面试。\n"
            "3) 每题给出评分标准与优秀回答思路（要点即可）。"
        ),
        expected_output=(
            "模拟面试题库（Markdown）：\n"
            "- 10-15 道问题，按类别分组\n"
            "- 每题包含：问题、考察点、评分标准、回答思路"
        ),
        agent=agents["mock_interviewer"],
        context=[resume_optimized],
    )

    return {
        "job_analysis": job_analysis,
        "resume_optimized": resume_optimized,
        "interview_questions": interview_questions,
    }
