"""ACT 2 demo — same scenario, same
three modes, same trace format.
The A/B/C proof, framework edition.

    python run_demo_lg.py
    python run_demo_lg.py --no-guardrails
    python run_demo_lg.py --no-tools

DRIVER'S HANDS: we stream graph
events into the SAME JSONL Trace so
Act 1 and Act 2 traces are diffable.
Real token/cost accounting in the
framework flows through callbacks /
LangSmith — pointer, not built here.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from langchain_core.messages import (
    HumanMessage,
)
from langgraph.errors import (
    GraphRecursionError,
)

from config import default_config      # noqa
from harness.trace import Trace         # noqa
from demo.run_demo import (             # noqa
    GOOD_TASK,
    VAGUE_TASK,
)
import langgraph_version.graph as G     # noqa


def _log(tr, node, update):
    tr.step()
    msgs = update.get("messages", [])
    for m in msgs:
        tc = getattr(
            m, "tool_calls", None
        )
        if tc:
            for c in tc:
                tr.log("tool", {
                    "name": c["name"],
                    "args": c["args"],
                })
        elif node == "tools":
            tr.log(
                "tool_result",
                str(m.content),
            )
        elif str(m.content).strip():
            tr.log(
                "final",
                str(m.content),
            )


def main():
    args = sys.argv[1:]
    cfg = default_config()
    tools = None

    if "--no-guardrails" in args:
        cfg.guardrails_on = False
        task = VAGUE_TASK
        limit = cfg.hard_iteration_cap * 2
        mode = "NO GUARDRAILS"
    elif "--no-tools" in args:
        task = GOOD_TASK
        tools = [
            G.lookup_order,
            G.calculate,
        ]
        limit = cfg.max_iterations * 2
        mode = "NO POLICY TOOL"
    else:
        task = GOOD_TASK
        limit = cfg.max_iterations * 2
        mode = "FULL HARNESS"

    print(f"=== MODE: {mode} (LG) ===")
    graph = G.build_graph(cfg, tools)
    tr = Trace(cfg)
    run_cfg = {
        "configurable": {
            "thread_id": "demo",
        },
        "recursion_limit": limit,
    }
    inp = {
        "messages": [
            HumanMessage(task)
        ]
    }
    stop = "final"
    iters = 0
    try:
        for chunk in graph.stream(
            inp,
            run_cfg,
            stream_mode="updates",
        ):
            for node, up in chunk.items():
                iters += 1
                _log(tr, node, up)
    except GraphRecursionError:
        # The framework's built-in
        # runaway catch fires here.
        stop = "recursion_limit"
        tr.log("stop", stop)

    tr.close({
        "iters": iters,
        "tokens": 0,
        "cost": 0.0,
        "stop": stop,
    })


if __name__ == "__main__":
    main()
