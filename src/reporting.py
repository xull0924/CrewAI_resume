from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class FinalReport:
    markdown: str
    filename: str


def build_final_report(*, target_role: str, keywords: str, job_report_md: str, resume_md: str, interview_md: str) -> FinalReport:
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"career_coach_report_{ts}.md"

    md = (
        f"# 求职辅导最终报告\n\n"
        f"- 目标岗位：{target_role}\n"
        f"- 关键词：{keywords}\n\n"
        f"---\n\n"
        f"## 阶段一：岗位分析报告\n\n{job_report_md}\n\n"
        f"---\n\n"
        f"## 阶段二：优化后的简历（Markdown）\n\n{resume_md}\n\n"
        f"---\n\n"
        f"## 阶段三：模拟面试题库\n\n{interview_md}\n"
    )

    return FinalReport(markdown=md, filename=filename)
