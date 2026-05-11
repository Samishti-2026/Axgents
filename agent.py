"""
Core LangChain AI Agent
-----------------------
Uses Groq (ultra-fast inference) + LangGraph ReAct agent with:
  - Conversation memory (remembers chat history via checkpointer)
  - Custom tools: calculator, web search, datetime
  - ReAct reasoning loop (Thought → Action → Observation → Answer)
"""

import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from tools import ALL_TOOLS

load_dotenv()

# ── System prompt ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a helpful, intelligent AI assistant with access to tools.

You follow a clear reasoning process:
1. Understand what the user is asking
2. Decide if a tool is needed
3. Use the tool and observe the result
4. Refine your understanding if needed
5. Give a clear, accurate final answer

Available tools:
- calculator: evaluate math expressions
- web_search: search the web for current information
- get_current_datetime: get the current date and time

IMPORTANT GUIDELINES:
- When web_search returns results, summarize the key information for the user
- If web_search fails or returns no results, provide a helpful answer based on your general knowledge
- Never just say "I'm unable to retrieve" - always try to provide useful information
- Be conversational and helpful, not robotic
- If you're genuinely unsure about something, explain what you do know and what you're uncertain about

Always be concise, accurate, and helpful."""

# ── Thread ID for memory ───────────────────────────────────────────────────────
# A single shared thread — all messages go into one conversation
DEFAULT_THREAD_ID = "main-session"


def build_agent():
    """Build and return a LangGraph ReAct agent with memory and tools."""

    # LLM — Groq (fast inference, tool-use optimized model)
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
        max_retries=2,
    )

    # In-memory checkpointer for conversation history
    memory = MemorySaver()

    # ReAct agent (LangGraph style — works with any tool-calling LLM)
    # Note: In langgraph 0.2.16+, system prompt is passed via state_modifier
    from langchain_core.messages import SystemMessage
    
    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        state_modifier=SystemMessage(content=SYSTEM_PROMPT),
        checkpointer=memory,
    )

    return agent


def run_agent(agent, message: str, thread_id: str = DEFAULT_THREAD_ID) -> dict:
    """
    Invoke the agent with a user message.
    Returns dict with 'output' and 'steps'.
    """
    config = {"configurable": {"thread_id": thread_id}}

    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=config,
    )

    # Extract final answer (last AI message)
    final_message = result["messages"][-1]
    output = final_message.content

    # Extract tool call steps — deduplicate by tool name to avoid flooding UI
    steps = []
    seen_tools = set()
    for msg in result["messages"]:
        if hasattr(msg, "name") and msg.name and msg.name not in seen_tools:
            seen_tools.add(msg.name)
            steps.append({
                "tool": msg.name,
                "input": getattr(msg, "tool_call_id", ""),
                "output": str(msg.content)[:300],  # truncate long outputs
            })

    return {"output": output, "steps": steps}


def clear_memory(agent, thread_id: str = DEFAULT_THREAD_ID):
    """Clear conversation memory for a thread."""
    # MemorySaver stores state per thread_id — overwrite with empty state
    config = {"configurable": {"thread_id": thread_id}}
    try:
        agent.checkpointer.storage.pop(thread_id, None)
    except Exception:
        pass  # Memory already empty
