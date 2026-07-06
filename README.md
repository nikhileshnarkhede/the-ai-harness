# The AI Harness

> A minimal, complete, **working** AI agent harness in plain Python —
> one small file per harness part. The repo structure *is* the article
> structure *is* the horse analogy.

Companion code for **Part 2** of the *Weights & Real Life* series,
"The AI Harness."

```
Agent = Model + Harness
```

The **model** is the horse: raw, powerful, directionless. The
**harness** is everything that turns that horsepower into steerable,
safe, observable work — the reins, the blinkers, the safety catches,
the driver's hands. This repo builds that harness twice:

- **Act 1 — `harness/`:** plain Python + one LLM API. Zero frameworks.
  The pedagogical spine. Every part is a small file you can read in
  one sitting.
- **Act 2 — `langgraph_version/`:** the *same* harness rebuilt in
  LangGraph, so you can see exactly which parts a framework absorbs —
  and which stay your job.

> **The payoff line:** the framework doesn't remove the harness.
> It ships you one.

![Harness anatomy](assets/03_harness_anatomy.png)

---

## The six parts

| File | Harness part | What it does |
|------|-------------|--------------|
| `model.py` | 🐎 The horse | The only file that calls the model API |
| `harness/loop.py` | Reins & bit | The `observe → think → act` loop |
| `harness/tools.py` | The traces | Tool registry; errors returned as feedback |
| `harness/context.py` | Blinkers | Fits the context window; cuts the middle |
| `harness/memory.py` | The logbook | State within a run; notes across runs |
| `harness/guardrails.py` | Safety catches | Budget, iteration, loop & arg checks |
| `harness/trace.py` | Driver's hands | Every event logged to JSONL + console |

Tables are fine here on GitHub — just not on LinkedIn.

---

## Quickstart (3 commands)

```bash
pip install -r requirements.txt
set ANTHROPIC_API_KEY=sk-ant-...      # Windows
python demo/run_demo.py
```

(*macOS/Linux:* `export ANTHROPIC_API_KEY=sk-ant-...`)

Runs end-to-end in under two minutes on one API key.

> **Model note:** the default model is set in `config.py`
> (`claude-sonnet-4-6`). `claude-sonnet-5` is the newer option — it's a
> one-line change. Confirm the model string and current pricing before
> you rely on the cost dial.

---

## The three demo modes

Same model in all three runs. **Only the harness changes.** That is the
whole argument of Part 2, and now it's runnable.

**Full harness** — the agent looks up order #1042, checks the *real*
refund policy via a tool, states the correct amount. Clean trace.

```bash
python demo/run_demo.py
```
```
[01] THINK {"tok": 812, "stop": "tool_use"}
[01] TOOL  {"name": "lookup_order", "args": {"order_id": "1042"}}
[01] TOOL_ {"order_id": "1042", "status": "shipped", ...}
[02] TOOL  {"name": "check_refund_policy", ...}
[03] FINAL Your #1042 qualifies for a full refund...
--- iters=4 tok=3140 $0.0091 stop=final
```

**No guardrails** — guardrails off + a deliberately vague prompt. The
agent loops; nothing stops it except the absolute hard cap of 25.
Watch the token counter climb.

```bash
python demo/run_demo.py --no-guardrails
```
```
[24] TOOL  {"name": "lookup_order", ...}
[25] STOP  iterations >= 25
--- iters=25 tok=41980 $0.12 stop=iterations >= 25
```

**No policy tool** — remove `check_refund_policy`. The model *invents*
a refund policy. The Part 1 horror story, reproduced live, on purpose.

```bash
python demo/run_demo.py --no-tools
```

---

## Act 2: the same harness, in LangGraph

```bash
python langgraph_version/run_demo_lg.py
python langgraph_version/run_demo_lg.py --no-guardrails
python langgraph_version/run_demo_lg.py --no-tools
```

The same three modes, the same customer scenario, the same JSONL trace
format — so Act 1 and Act 2 traces are diffable. Act 2 reuses Act 1's
**exact** three tool functions (imported, not rewritten): the tools
were never the hard part.

**Where the ~600 lines went.** Act 1 is ~600 lines of harness. Act 2's
`graph.py` is ~80. The missing 500 lines went *into the framework* —
which is a harness someone else built. What it absorbs, you no longer
see; the parts it doesn't absorb — your budget caps, your arg
validation, your business policies — are still your job.

---

## This is a teaching harness, not a production one

It's built to be *read*, one file at a time. For production you'd add:
tool sandboxing and auth, real evals, a task queue, retries with
proper backoff, structured token/cost accounting (Act 2 points at
LangSmith for this), and secrets management. This repo deliberately
stops short of all of that so each part stays explainable.

**Dependency isolation:** delete `langgraph_version/` and Act 1 still
runs on its single dependency.

---

## Links

- **Part 1 article:** "The AI Harness" — *Weights & Real Life* (LinkedIn)
- **Newsletter:** *Weights & Real Life*

MIT licensed. Contributions and corrections welcome.
