from __future__ import annotations

import streamlit as st

from src.crew import run_career_coach_flow
from src.reporting import build_final_report


st.set_page_config(page_title="智能多角色协作求职辅导系统", layout="wide")

st.title("智能多角色协作求职辅导系统")
st.caption("基于 CrewAI 的多角色协作：岗位研究 → 简历优化 → 模拟面试")

st.markdown(
    """
<style>
  .block-container { padding-top: 1.4rem; }
  div[data-testid="stMetric"] { border-radius: 12px; }
  div[data-testid="stAlert"] { border-radius: 12px; }
  div[data-testid="stStatus"] { border-radius: 12px; }
  div[data-testid="stDownloadButton"] button { border-radius: 10px; }
  div[data-testid="stForm"] { border-radius: 14px; border: 1px solid rgba(49,51,63,0.18); padding: 0.8rem; }
  .stage-card { border: 1px solid rgba(49,51,63,0.18); border-radius: 14px; padding: 0.9rem; background: rgba(255,255,255,0.02); }
</style>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("输入参数")
    with st.form("input_form", clear_on_submit=False):
        target_role = st.text_input("求职意向岗位", value="", placeholder="例如：Python 后端 / 数据分析师 / NLP 算法")
        keywords = st.text_area(
            "个人核心技能/经历关键词",
            value="",
            height=140,
            placeholder="例如：FastAPI, MySQL, Redis, Docker, 性能优化, 推荐系统",
        )
        run_btn = st.form_submit_button("开始全流程求职分析")

    st.divider()
    st.markdown(
        """
**提示**
- 关键词建议包含：技术栈 / 项目名称 / 业务场景
- 结果以 Markdown 输出，可直接下载
"""
    )

top = st.container()

with top:
    st.info("填写左侧信息后点击运行：系统会按三阶段输出结果。", icon="ℹ️")

col1, col2, col3 = st.columns(3, gap="large")

if run_btn:
    if not target_role.strip() or not keywords.strip():
        st.error("请先填写：求职意向岗位 与 个人核心技能/经历关键词")
    else:
        try:
            with st.status("正在执行多角色协作流程…", expanded=True) as status:
                status.update(label="阶段一：岗位研究（检索与分析）…", state="running")
                result = run_career_coach_flow(target_role=target_role.strip(), keywords=keywords.strip())
                status.update(label="流程完成：已生成三阶段结果", state="complete")

            report = build_final_report(
                target_role=target_role.strip(),
                keywords=keywords.strip(),
                job_report_md=result.job_report_md,
                resume_md=result.resume_md,
                interview_md=result.interview_md,
            )

            with col1:
                st.markdown("<div class='stage-card'>", unsafe_allow_html=True)
                st.subheader("阶段一：岗位分析")
                st.caption("输出：岗位画像、核心关键词、能力要求与差距建议")
                st.markdown(result.job_report_md)
                st.markdown("</div>", unsafe_allow_html=True)

            with col2:
                st.markdown("<div class='stage-card'>", unsafe_allow_html=True)
                st.subheader("阶段二：简历优化")
                st.caption("输出：对齐岗位关键词的简历 Markdown（含 STAR 项目经历）")
                st.markdown(result.resume_md)
                st.markdown("</div>", unsafe_allow_html=True)

            with col3:
                st.markdown("<div class='stage-card'>", unsafe_allow_html=True)
                st.subheader("阶段三：模拟面试")
                st.caption("输出：面试题库 + 考察点/评分标准/回答思路")
                st.markdown(result.interview_md)
                st.markdown("</div>", unsafe_allow_html=True)

            st.divider()
            st.subheader("最终报告")
            with st.expander("展开查看 Markdown 预览", expanded=True):
                st.markdown(report.markdown)

            st.download_button(
                label="下载最终报告 Markdown",
                data=report.markdown.encode("utf-8"),
                file_name=report.filename,
                mime="text/markdown",
            )
        except Exception as e:
            st.exception(e)
