# 智能多角色协作求职辅导系统（CrewAI）

基于需求文档实现的 MVP：使用 CrewAI 编排 3 个智能体（岗位研究员 / 简历优化师 / 模拟面试官），按顺序执行 3 个核心任务，并用 Streamlit 提供 Web 交互与结果展示。

## 1. 功能概览

- 输入：求职意向岗位、个人核心技能/经历关键词（必填）
- 阶段一：岗位研究员
  - 调用 Job Search Tool（模拟）检索岗位并总结核心要求
  - 输出：岗位分析报告（岗位名称/公司/核心关键词等）
- 阶段二：简历优化师
  - 读取岗位分析报告
  - 调用 Resume Lookup Tool（模拟向量检索）返回相关经历片段
  - 输出：优化后的简历 Markdown（包含 STAR 法则强化的项目经历）
- 阶段三：模拟面试官
  - 基于优化简历生成挑战性面试题 + 解析（含评分标准与答题思路）
  - 输出：面试题库 Markdown
- 前端：分栏展示阶段结果；提供最终报告 Markdown 预览与下载

## 2. 运行环境

- Python 3.8+
- 依赖见 `requirements.txt`

## 3. 快速开始

1) 创建并激活虚拟环境（示例）

- Windows PowerShell：
  - `python -m venv .venv`
  - `.venv\Scripts\Activate.ps1`

2) 安装依赖

- `pip install -r requirements.txt`

3) 配置密钥

- 复制 `.env.example` 为 `.env`
- 使用 DeepSeek：填写 `DEEPSEEK_API_KEY`（默认会自动优先使用 DeepSeek）
- 如需强制指定：设置 `LLM_PROVIDER=deepseek` 或 `LLM_PROVIDER=openai`

4) 启动

- `streamlit run app.py`

## 4. 目录结构

- `app.py`：Streamlit Web UI
- `src/crew.py`：CrewAI 编排入口
- `src/agents.py`：智能体定义
- `src/tasks.py`：任务定义（expected_output 明确）
- `src/tools/`：工具层（JobSearch / ResumeLookup），参数 Schema 使用 Pydantic
- `src/reporting.py`：Markdown 报告拼装与下载

## 5. 说明

- 当前工具层使用“模拟数据源”，后续可无缝替换为真实 Job API、爬虫或向量数据库（Pinecone/Milvus）。
- 任何 API Key 均通过环境变量读取，禁止硬编码。
