"""REINS & BIT — the agent loop.
The entire loop is ~30 lines.
Everything else in this repo is
what keeps those 30 lines from
ruining your weekend."""

from .context import fit
from .guardrails import (
    Veto,
    check_budget,
    check_iterations,
    check_loop_repeat,
    validate_tool_call,
)
from .memory import new_state
from .tools import (
    run_tool,
    tool_schemas,
)


SYSTEM = (
    "You are a support agent for a "
    "small shop. Use the tools to "
    "find facts. Never invent a "
    "policy or an order — look it "
    "up. When done, reply to the "
    "customer directly."
)


def run(task, cfg, tr, model,
        tools=None, system=None):
    """observe -> think -> act.

    Stops when: the model gives a
    final answer (no tool call), an
    iteration cap is hit, or a
    guardrail vetoes."""
    msgs = new_state(task)
    schemas = tool_schemas(tools)
    system = system or SYSTEM
    tokens = 0
    cost = 0.0
    calls = []
    stop = "final"
    i = 0

    while True:
        i += 1
        tr.step()

        # REINS: the runaway stop.
        try:
            check_iterations(i, cfg)
        except Veto as v:
            stop = str(v)
            tr.log("stop", stop)
            break

        # BLINKERS: fit the window,
        # then THINK.
        fitted = fit(msgs, cfg)
        resp, use = model.think(
            fitted, schemas, system
        )
        tokens += use["in"] + use["out"]
        cost += (
            use["in"] * cfg.in_price
            + use["out"] * cfg.out_price
        )
        tr.log("think", {
            "tok": tokens,
            "stop": resp.stop_reason,
        })

        # SAFETY: budget stop.
        if cfg.guardrails_on:
            try:
                check_budget(
                    tokens, cost, cfg
                )
            except Veto as v:
                stop = str(v)
                tr.log("stop", stop)
                break

        msgs.append(
            _assistant_msg(resp)
        )

        # Did the horse stop, or ask
        # to pull a tool?
        tc = _tool_call(resp)
        if tc is None:
            stop = "final"
            tr.log(
                "final",
                _final_text(resp),
            )
            break

        name, args, cid = tc
        calls.append(f"{name}:{args}")
        tr.log("tool", {
            "name": name,
            "args": args,
        })

        # SAFETY: validate + un-stick.
        if cfg.guardrails_on:
            try:
                validate_tool_call(
                    name, args
                )
                check_loop_repeat(calls)
            except Veto as v:
                stop = str(v)
                tr.log(
                    "guardrail_veto",
                    stop,
                )
                break

        # ACT: run tool, feed result
        # back as the next observation.
        result = run_tool(name, args)
        tr.log("tool_result", result)
        msgs.append(
            _tool_result_msg(
                cid, result
            )
        )

    summary = {
        "iters": i,
        "tokens": tokens,
        "cost": cost,
        "stop": stop,
    }
    return {
        "messages": msgs,
        "summary": summary,
    }


# --- small block helpers ---
# Note: fit() only trims past
# context_max_messages (20), so the
# short demos never split a
# tool_use / tool_result pair.


def _assistant_msg(resp):
    blocks = []
    for b in resp.content:
        if b.type == "text":
            blocks.append({
                "type": "text",
                "text": b.text,
            })
        elif b.type == "tool_use":
            blocks.append({
                "type": "tool_use",
                "id": b.id,
                "name": b.name,
                "input": b.input,
            })
    return {
        "role": "assistant",
        "content": blocks,
    }


def _tool_call(resp):
    for b in resp.content:
        if b.type == "tool_use":
            return (
                b.name,
                b.input,
                b.id,
            )
    return None


def _final_text(resp):
    out = [
        b.text
        for b in resp.content
        if b.type == "text"
    ]
    return " ".join(out)


def _tool_result_msg(cid, result):
    return {
        "role": "user",
        "content": [{
            "type": "tool_result",
            "tool_use_id": cid,
            "content": result,
        }],
    }
