"""SAFETY CATCHES — the guardrails.
Each function ends the sentence:
'Without this check, the agent
would ______.'"""

import time


class Veto(Exception):
    """Raised to stop the loop with
    a human-readable reason that
    lands in the trace."""


def check_budget(tokens, cost, cfg):
    # ...burn your whole month's
    # API spend on one runaway task.
    if tokens > cfg.max_total_tokens:
        raise Veto(
            f"tokens {tokens} > "
            f"{cfg.max_total_tokens}"
        )
    if cost > cfg.max_cost_usd:
        raise Veto(
            f"cost ${cost:.2f} > "
            f"${cfg.max_cost_usd}"
        )


def check_iterations(i, cfg):
    # ...loop forever, thinking
    # without ever finishing.
    cap = (
        cfg.max_iterations
        if cfg.guardrails_on
        else cfg.hard_iteration_cap
    )
    if i >= cap:
        raise Veto(
            f"iterations >= {cap}"
        )


def validate_tool_call(name, args):
    # ...call tools that don't exist
    # or pass malformed arguments.
    from .tools import REGISTRY
    if name not in REGISTRY:
        raise Veto(
            f"unknown tool: {name}"
        )
    if name == "lookup_order":
        oid = str(
            args.get("order_id", "")
        )
        if not oid.isdigit():
            raise Veto(
                f"bad order_id: {oid}"
            )


def check_loop_repeat(history):
    # ...get stuck repeating the
    # same failed action forever.
    if len(history) < 3:
        return
    last3 = history[-3:]
    if len(set(last3)) == 1:
        raise Veto(
            "stuck: same call x3"
        )


def retry(fn, n, wait=0.5):
    """Bounded retries with a
    one-line backoff."""
    last = None
    for k in range(n + 1):
        try:
            return fn()
        except Exception as e:
            last = e
            time.sleep(wait * (k + 1))
    raise last
