from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_core.tools import tool
import os

# ── 搜索工具 ─────────────────────────────────────────
@tool
def web_search(query: str) -> str:
    """
    Search the web for current information.
    Use this when the user asks about news, facts, real-time data,
    or anything that requires up-to-date information beyond your knowledge cutoff.
    """
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No results found."
        return "\n\n".join(
            f"[{r['title']}]\n{r['href']}\n{r['body']}"
            for r in results
        )
    except Exception as e:
        return f"Search failed: {e}"

# ── LLM + 工具集 ─────────────────────────────────────
llm = ChatOpenAI(
    temperature=0,
    model=os.getenv("MODEL_NAME", "deepseek-chat"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"),
)

math_tools = load_tools(["llm-math"], llm=llm)
all_tools = [web_search] + math_tools

agent = create_react_agent(llm, all_tools)

# ── 入口 ─────────────────────────────────────────────
def run_agent(prompt: str) -> str:
    result = agent.invoke({"messages": [("user", prompt)]})
    return result["messages"][-1].content

if __name__ == "__main__":
    # 大数计算 — 强迫走 math tool
    print("=== 数学 Tool ===")
    print(run_agent("计算 34872 乘以 15893 除以 24 的三次方根"))
    print()

    # 搜索 — 需要实时信息
    print("=== 搜索 Tool ===")
    print(run_agent("2026年5月 AI 领域发生了什么重大事件？搜索最新信息。"))
