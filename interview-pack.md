# 面试材料包 — 多工具 AI Agent 项目

## Profile

- 目标岗位：AI 智能体开发实习生（AI Agent Development Intern）
- 当前水平：学过黑马程序员 LangChain 课程（Models/Prompts/Tools/Memory/实战），独立项目经验少
- 技术栈：Python + LangChain / LangGraph
- 时间预算：1-2 天
- 资源：Windows 11，无 GPU，无 Docker，DeepSeek API
- 运行深度：smoke-test + 一个可讲改造
- 项目状态：已 clone，已跑通，已添加自定义 Tool

---

## STAR 简历项目（4-5 行）

**多工具 AI 智能体 — 基于 LangGraph + FastAPI + DeepSeek**

- 针对 AI Agent 岗位需求，选择开源项目 `nworkskills/agents` 作为基线，将其从旧版 LangChain API (`initialize_agent`) 完整迁移至 LangChain 1.x + LangGraph 的 `create_react_agent` 架构
- 分析 ReAct（Reasoning + Acting）智能体运行机理：LLM 推理 → 工具选择 → 工具执行 → 结果整合的循环决策链路
- 使用 `@tool` 装饰器新增自定义 web_search 工具，与内置 llm-math 工具组成双工具 Agent，实现智能体根据问题类型自动路由到正确工具
- 用 FastAPI + Pydantic 将 Agent 封装为 RESTful 服务，通过 `.env` 配置实现模型供应商（DeepSeek/OpenAI/硅基流动）一行切换，无需改代码
- 产出：可运行项目 + 双工具路由验证（数学计算 34.23、实时新闻搜索 6 条结果）+ 本地一键启动脚本

### 禁用词自查

- 没有"熟练掌握"、"显著提升"等空话
- 没有声称"独立完成系统"
- 每个动词都对应具体代码或命令

---

## 面试官拷问 Q&A

### Q1: 这个项目和 AI Agent 岗位 JD 的匹配点在哪里？

JD 核心要求：①熟悉 LLM 及智能体开发平台（LangChain）②理解 Prompt Engineering ③熟悉 Python + Docker + Ubuntu。

匹配：
- **LangChain**：项目直接使用 LangChain 1.x + LangGraph，是 JD 点名的技术栈
- **Prompt Engineering**：Agent 的核心是 ReAct 提示——系统自动生成 "你可以用这些工具，每次输出 Thought/Action/Observation" 的结构化 Prompt，我通过 `create_react_agent` 的源码理解了这套机制
- **智能体设计**：从单 Tool Agent 扩展到双 Tool Agent，正是 JD 说的 "设计方案" 和 "定制化开发"

### Q2: ReAct 模式具体怎么工作的？以"34872×15893÷24³ 的立方根"为例。

1. **Thought（推理）**：Agent 收到问题 → "这涉及大数运算，我需要用 llm-math 工具"
2. **Action（行动）**：Agent 生成工具调用 → `llm-math({"query": "34872 * 15893 / 24**3"})`
3. **Observation（观察）**：工具返回 `40091.1962...`
4. **Thought（再推理）**："我拿到了商，还需要算立方根"
5. **Action（再行动）**：第二次调用 `llm-math` 算立方根
6. **Final Answer**："答案是 34.23"

面试官追问 "如果工具调用失败怎么办？"→ Agent 在 ReAct 循环中会重试。如果持续失败，最终返回错误信息给用户。我把搜索工具的异常包在 `try/except` 里返回 `"Search failed: {e}"`。

### Q3: 为什么要把旧版 `initialize_agent` 换成 `create_react_agent`？

`initialize_agent` 是 LangChain 0.x 的遗留 API，在 LangChain 1.x 中被标记为 deprecated。新的 `create_react_agent` 来自 **LangGraph** 包，底层是状态图而非简单链：

- 旧版：一次性链式调用，不支持复杂循环和条件分支
- 新版：基于图的状态机，Model Node ↔ Tool Node 之间可以有条件的循环，天然支持多步推理

迁移过程让我理解了 LangChain 生态的架构演进：**链（Chain）→ 图（Graph）→ 智能体（Agent）**。

### Q4: 自定义 web_search 工具怎么实现的？为什么用 @tool 装饰器？

```python
@tool
def web_search(query: str) -> str:
    """Search the web for current information..."""
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=3))
    ...
```

`@tool` 装饰器做了三件事：
1. 把函数的 **docstring** 自动转为 Tool 的描述（Agent 靠这个描述决定什么时候用这个工具）
2. 把参数类型注解 `query: str` 转成 Tool 的 input schema
3. 包装为 LangChain 的 `BaseTool` 对象，可以被 `create_react_agent` 直接识别

关键点：**docstring 写得好不好，直接决定 Agent 会不会在正确时机选择这个工具**。这是 Prompt Engineering 的工程体现。

### Q5: 为什么用 DeepSeek 而不是 OpenAI？

- **成本**：DeepSeek API 定价远低于 OpenAI GPT-4o
- **兼容性**：DeepSeek 完全兼容 OpenAI 协议，只需要改 `.env` 里的 `OPENAI_BASE_URL` 和 `MODEL_NAME`
- **可切换**：整个项目模型无关——想换 OpenAI / 硅基流动 / 阿里百炼，改三行配置即可

### Q6: 为什么用 FastAPI 而不是 Flask？

Flask 是 WSGI 框架，同步阻塞模型。Agent 每次请求需要等待 DeepSeek API 响应（3-10 秒），同步模式下 10 个并发用户就得排队。

FastAPI 是 ASGI 框架，天然支持异步并发，在等待 LLM 回复时可以处理其他请求。另外 Pydantic 的自动校验省掉了手写请求验证代码。

### Q7: 如果要把这个 Agent 部署到生产环境，你会考虑什么？

1. **API Key 管理**：当前 `.env` 文件方式不适合生产，应该用密钥管理服务（如环境变量注入、Vault）
2. **并发与限流**：DeepSeek API 有 QPS 限制，需要加请求队列和 rate limiter
3. **错误重试**：LLM API 偶尔超时或 429，需要 exponential backoff 重试
4. **监控**：记录每次 Agent 调用的 latency、tool 选择分布、失败率
5. **成本控制**：每次 Agent 调用可能有多次 LLM 请求（ReAct 循环），需要追踪 token 消耗

### Q8: 这个项目最大的限制是什么？下一步你怎么做？

**限制**：
- 只有 2 个 Tool，覆盖面窄
- 没有 Memory/对话历史，每次请求是独立的
- Agent 的 ReAct 循环次数没有上限，极端情况下可能死循环

**下一步**：
- 加 Memory 让 Agent 记住上下文
- 加更多 Tool（如查数据库、读本地文件）
- 用 LangSmith 追踪 Agent 的决策链路，分析 tool 选择准确率

---

## 核心代码讲解稿（面试现场 5 分钟讲清楚）

### 启动

```bash
cd D:\FILE\CODE\py\agents
uv run python chatapp/api.py     # FastAPI 服务
# 或者直接测试 Agent
uv run python chatapp/agent.py
```

### 配置 (.env)

```
OPENAI_API_KEY=sk-xxx          # DeepSeek API Key
OPENAI_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-chat
```

### 架构（从外到内）

```
HTTP POST /ask  {"prompt": "..."}
    │
    ▼
api.py: Query(prompt)  ← Pydantic 校验
    │
    ▼
agent.py: run_agent()
    │
    ▼
create_react_agent(llm, [web_search, llm-math])
    │
    ├── LLM 推理 → 需要搜索？
    │       │ 是 → web_search(query) → 结果回传 Agent → 再推理
    │       │ 否 → 需要计算？
    │               │ 是 → llm-math(expr) → 结果回传 Agent → 再推理
    │               │ 否 → 直接回答
    │
    ▼
最终回答 → FastAPI 返回 JSON
```

### 关键状态变化（消息列表）

```
初始: [HumanMessage("34872×15893÷24³的立方根?")]
      → LLM 输出 AIMessage(想调 llm-math)
      → ToolMessage(llm-math 返回 34.23)
      → LLM 输出 AIMessage("答案是 34.23")
最终: result["messages"][-1].content → "答案是 34.23"
```

### 我的改动

| 文件 | 改了什么 |
|------|---------|
| `agent.py` | 核心：旧 `initialize_agent` → 新 `create_react_agent`；新增 `web_search` 工具；多工具注册 |
| `chatopenai_api_langchain.py` | `langchain.schema` → `langchain_core.messages` 导入路径修复 |
| `openai_chatcompletion.py` | `openai.ChatCompletion.create` → `client.chat.completions.create`（新版 SDK） |
| `.env` | 新增 `OPENAI_BASE_URL` + `MODEL_NAME` 配置 |

### 一个坑：duckduckgo-search → ddgs

搜索库 `duckduckgo_search` 已改名为 `ddgs`，导入方式变了。最初直接 `pip install duckduckgo-search` 能装但跑时报 RuntimeWarning。排查过程：看 warning 消息 → 卸载旧包 → 安装 `ddgs` → 修改 import。这种依赖演变的排查在真实开发中非常常见。

---

## PPT 提示词

把下面这段发给 AI PPT 工具（如 Gamma、美图 AI PPT）：

> 帮我做一个技术面试用的项目展示 PPT，主题是 "多工具 AI 智能体 — 基于 LangGraph + FastAPI"。包含以下内容：
>
> 1. **封面**：项目名称 + 目标岗位 "AI Agent 开发实习生" + 技术栈标签 (Python / LangGraph / FastAPI / DeepSeek)
> 2. **项目来源**：为什么选 nworkskills/agents 作为基线——与 JD 要求高度匹配、轻量、可在 Windows 无 GPU 环境下跑
> 3. **架构图**：用户 → FastAPI → Agent → [搜索工具 / 数学工具] → DeepSeek API。用流程图画出 ReAct 循环（推理→行动→观察→推理→回答）
> 4. **技术迁移**：旧 API (initialize_agent) vs 新 API (create_react_agent)，一句话解释为什么迁移
> 5. **改造亮点**：用 @tool 装饰器 20 行代码自定义搜索工具，Agent 自动选择正确工具
> 6. **验证结果**：数学题 34.23 ✅ / 搜索返回 6 条实时新闻 ✅
> 7. **模型无关设计**：改 .env 三行切换供应商，一张表列出 DeepSeek/OpenAI/硅基流动的配置差异
> 8. **限制与计划**：加 Memory、加更多 Tool、LangSmith 监控、生产部署考虑
>
> 风格：深色背景、蓝绿色调、每页不超过 5 个要点、中英文技术术语混用。

---

## 投递检查表

投简历前逐项检查：

- [ ] 简历 4-5 行是否直接命中 JD（LangChain、Agent、Prompt Engineering、Python）？
- [ ] 是否能用口语讲清 "用户问题 → Agent → 选工具 → 调 DeepSeek → 返回" 这条链路？
- [ ] 是否准备好被追问 "ReAct 循环具体几步"、"Tool 怎么注册"、"为什么要迁移 API"？
- [ ] 如果没有完整指标 → 是否已改为 "工程产出 + 实验设计 + 下一步计划"？
- [ ] 是否准备好回答 "最大限制" → Memory / Tool 数量 / 死循环风险？
- [ ] 项目代码是否可以随时 `uv run python chatapp/agent.py` 演示给面试官？
- [ ] `.env` 文件是否已加入 `.gitignore`（避免 API Key 泄露）？
