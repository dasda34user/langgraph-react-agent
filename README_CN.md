# 双工具 ReAct Agent — 学习指南

## 项目概述

最简 Agent 项目。LangGraph ReAct Agent + 2 个 Tool + FastAPI。

## 核心概念

### 1. ReAct 循环

```
用户: "25×4+10=?"
  │
Agent 推理: "需要计算" → 调用 llm-math Tool
  │
Tool 返回: 110
  │
Agent 推理: "已得到答案" → 输出 "110"
```

### 2. @tool 装饰器

```python
@tool
def web_search(query: str) -> str:
    """Search the web for current information."""
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=3))
    return "\n\n".join(f"{r['title']}\n{r['body']}" for r in results)
```

`@tool` 做了三件事: ① docstring → Tool 描述 ② 参数类型 → input schema ③ 包装为 LangChain BaseTool

### 3. create_react_agent

```python
agent = create_react_agent(llm, [web_search, llm_math])
result = agent.invoke({"messages": [("user", "25*4+10=?")]})
```

LangGraph 内部把 LLM 和 Tools 绑成循环图: LLM 决策 → Tool 执行 → LLM 再决策 → 最终回答

## 文件结构

| 文件 | 作用 |
|------|------|
| `chatapp/agent.py` | Agent 定义 |
| `chatapp/api.py` | FastAPI 接口 |
| `chatapp/openai_chatcompletion.py` | 原生 OpenAI API (对比参考) |

## 启动

```bash
uv run python chatapp/agent.py        # CLI
uv run python chatapp/api.py          # FastAPI (http://localhost:8000/docs)
```
