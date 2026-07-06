"""BLINKERS — context control.
Keep the horse looking at the
road: the task and what's recent.
Cut the middle, not the ends."""


def _trim_result(text, limit):
    if len(text) <= limit:
        return text
    return text[:limit] + " [truncated]"


def fit(messages, cfg):
    """Keep the first task message
    and the most recent N. The
    middle collapses to one line.

    Context rot: an agent gets
    dumber as history grows. The
    blinker cuts the stale middle,
    keeping goal + recent state."""
    keep = cfg.context_max_messages
    if len(messages) <= keep + 1:
        return _truncate_all(
            messages, cfg
        )

    head = messages[:1]
    tail = messages[-keep:]
    gap = {
        "role": "user",
        "content": (
            "...earlier steps "
            "trimmed..."
        ),
    }
    out = head + [gap] + tail
    return _truncate_all(out, cfg)


def _truncate_all(messages, cfg):
    """Cap any single oversized
    tool result so one giant blob
    can't blow the window."""
    lim = cfg.max_tool_result_chars
    out = []
    for m in messages:
        c = m.get("content")
        if isinstance(c, str):
            m = {
                **m,
                "content":
                    _trim_result(c, lim),
            }
        out.append(m)
    return out
