"""DRIVER'S HANDS — the trace.
You can't trust what you can't
see. Every event, logged."""

import json
import time
from pathlib import Path


class Trace:
    """Writes JSONL to a run file
    AND pretty-prints to console.

    The console lines become the
    article screenshots. The JSONL
    lets Act 1 and Act 2 be
    diffed."""

    def __init__(self, cfg):
        self.i = 0
        Path(cfg.trace_dir).mkdir(
            exist_ok=True
        )
        stamp = int(time.time())
        self.path = (
            Path(cfg.trace_dir)
            / f"run_{stamp}.jsonl"
        )
        self.fh = open(
            self.path, "w",
            encoding="utf-8",
        )

    def log(self, event, data):
        rec = {
            "step": self.i,
            "event": event,
            "data": data,
        }
        self.fh.write(
            json.dumps(rec) + "\n"
        )
        self.fh.flush()
        self._show(event, data)

    def step(self):
        self.i += 1

    def _show(self, event, data):
        tag = event.upper()[:5]
        n = f"[{self.i:02d}]"
        line = _fmt(data)
        print(f"{n} {tag:5} {line}")

    def close(self, summary):
        self.log("summary", summary)
        self.fh.close()
        s = summary
        print(
            "--- "
            f"iters={s['iters']} "
            f"tok={s['tokens']} "
            f"${s['cost']:.4f} "
            f"stop={s['stop']}"
        )


def _fmt(data):
    if isinstance(data, dict):
        return json.dumps(data)[:80]
    return str(data)[:80]
