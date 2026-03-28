from __future__ import annotations

"""CrewAI 编排入口。

这个文件负责把项目里分散的几块能力“组装”成可执行的完整闭环：

1) 读取配置（选择 DeepSeek/OpenAI、模型名、base_url 等）
2) 初始化 LLM（CrewAI 的统一模型调用封装）
3) 初始化工具（岗位检索 / 简历片段检索）
4) 构建三位 Agent（岗位研究员 / 简历优化师 / 模拟面试官）
5) 构建三段 Task（按顺序串联，并用 context 传递上游输出）
6) 创建 Crew 并 kickoff 执行，最终把三个阶段产物返回给 Streamlit UI

注意：
- 本项目采用 Process.sequential（严格按阶段顺序执行），符合需求文档的闭环流水线。
- 不在这里做任何 UI 相关逻辑；UI 在 app.py 中。
"""

from dataclasses import dataclass

from crewai import Crew, Process

from .agents import build_agents
from .config import load_config
from .llm import build_llm
from .tasks import build_tasks
from .tools.job_search import JobSearchTool
from .tools.resume_lookup import ResumeLookupTool


@dataclass(frozen=True)
class RunResult:
    """给 UI 层使用的结构化输出。

    三个字段分别对应需求文档的三个阶段产物（都用 Markdown 承载，便于展示/下载）。
    """

    job_report_md: str
    resume_md: str
    interview_md: str


def run_career_coach_flow(*, target_role: str, keywords: str) -> RunResult:
    """执行“智能多角色协作求职辅导”全流程。

    参数
    - target_role: 用户的目标岗位（例如：Python 后端、数据分析师）
    - keywords: 用户的核心技能/经历关键词（用于检索与对齐）

    返回
    - RunResult：三阶段 Markdown 结果

    这个函数被 Streamlit UI 直接调用，因此：
    - 需要尽量抛出“可理解”的异常（例如缺少 API key），便于 UI 友好呈现。
    - 不在这里打印/保存文件；只返回内容给 UI 处理。
    """

    # 1) 读取环境变量与 .env（provider/model/key/base_url 等）
    config = load_config()

    # 2) 初始化 LLM（CrewAI 的 LLM 抽象，支持 OpenAI-compatible，比如 DeepSeek）
    llm = build_llm(config)

    # 3) 初始化工具层（当前为模拟数据源；后续可以无缝替换为真实 API/向量库）
    job_search_tool = JobSearchTool()
    resume_lookup_tool = ResumeLookupTool()

    # 4) 构建三位 Agent，并注入工具与 LLM
    agents = build_agents(
        llm=llm,
        job_search_tool=job_search_tool,
        resume_lookup_tool=resume_lookup_tool,
    )

    # 5) 构建三段任务（阶段二/三会通过 context 读取上游输出）
    tasks = build_tasks(agents=agents, target_role=target_role, keywords=keywords)

    # 6) 组装 Crew：指定参与的 agents、tasks 和执行策略
    crew = Crew(
        agents=[
            agents["job_researcher"],
            agents["resume_optimizer"],
            agents["mock_interviewer"],
        ],
        tasks=[
            tasks["job_analysis"],
            tasks["resume_optimized"],
            tasks["interview_questions"],
        ],
        # 顺序执行：严格阶段一→二→三
        process=Process.sequential,
        verbose=True,
    )

    # kickoff() 会触发整条链路执行。
    # 返回值通常是“聚合的最终输出”，但不同版本的 CrewAI 对 task 输出暴露方式可能有差异。
    output = crew.kickoff()

    # 7) 优先从每个 Task 的 output 中取“该阶段的原始文本输出”。
    # 在大多数 CrewAI 版本中，Task 会在执行后挂载 output。
    job_report_md = str(tasks["job_analysis"].output.raw) if tasks["job_analysis"].output else ""
    resume_md = str(tasks["resume_optimized"].output.raw) if tasks["resume_optimized"].output else ""
    interview_md = str(tasks["interview_questions"].output.raw) if tasks["interview_questions"].output else ""

    # 8) 兜底：如果某些版本里 task.output 取不到，则至少给 UI 返回 kickoff 的聚合输出，避免空白。
    # 这不是最理想的情况，但能保证“跑得起来”，后续可按你实际安装的 CrewAI 版本再做更精确的提取。
    if not (job_report_md and resume_md and interview_md):
        combined = str(output)
        if not job_report_md:
            job_report_md = combined
        if not resume_md:
            resume_md = combined
        if not interview_md:
            interview_md = combined

    # 9) 返回给 UI：UI 负责展示、拼装最终报告与下载。
    return RunResult(job_report_md=job_report_md, resume_md=resume_md, interview_md=interview_md)
