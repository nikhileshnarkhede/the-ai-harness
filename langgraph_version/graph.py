"""ACT 2 — the whole harness as a
LangGraph StateGraph. Same six
parts. Watch which ones the
framework quietly absorbs.

Verified against LangGraph 1.2.x /
langchain-anthropic 1.4.x."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from langchain_anthropic import (
    ChatAnthropic,
)
from langchain_core.messages import (
    SystemMessage,
)
from langchain_core.tools import tool
from langgraph.checkpoint.memory import (
    MemorySaver,
)
from langgraph.graph import (
    START,
    MessagesState,
    StateGraph,
)
from langgraph.prebuilt import (
    ToolNode,
    tools_condition,
)

from config import default_config  # noqa
from harness.loop import SYSTEM     # noqa
# THE TRACES: reuse Act 1's exact
# functions. Do not rewrite them —
# the tools were never the hard part.
from harness import tools as t      # noqa


@tool
def lookup_order(order_id: str) -> str:
    """Look up an order by its id."""
    return t.lookup_order(order_id)


@tool
def calculate(expression: str) -> str:
    """Evaluate simple arithmetic."""
    return t.calculate(expression)


@tool
def check_refund_policy() -> str:
    """Return the real refund policy."""
    return t.check_refund_policy()


TOOLS = [
    lookup_order,
    calculate,
    check_refund_policy,
]


def build_graph(cfg=None, tools=None):
    """The entire Act 1 harness, now
    ~30 lines of graph wiring."""
    cfg = cfg or default_config()
    tools = tools or TOOLS

    model = ChatAnthropic(
        model=cfg.model,
        max_tokens=(
            cfg.max_tokens_per_call
        ),
    ).bind_tools(tools)

    def agent(state):
        # BLINKERS: keep recent N.
        # (trim_messages is the
        # built-in alternative; you
        # still choose the policy.)
        keep = cfg.context_max_messages
        recent = state["messages"][-keep:]
        sys = SystemMessage(SYSTEM)
        out = model.invoke(
            [sys] + recent
        )
        return {"messages": [out]}

    g = StateGraph(MessagesState)
    g.add_node("agent", agent)
    # THE TRACES: ToolNode absorbs
    # dispatch + error-as-string.
    g.add_node("tools", ToolNode(tools))
    g.add_edge(START, "agent")
    # REINS & BIT: the hand-written
    # while-loop becomes topology.
    g.add_conditional_edges(
        "agent", tools_condition
    )
    g.add_edge("tools", "agent")

    # SAFETY CATCHES: recursion_limit
    # (set at invoke time) covers the
    # runaway. Budget caps, arg
    # validation and repeat-detection
    # are NOT absorbed — still yours.

    # THE LOGBOOK: the checkpointer is
    # cross-run memory in one line.
    return g.compile(
        checkpointer=MemorySaver()
    )
