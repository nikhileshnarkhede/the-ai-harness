"""THE SHOW — Act 1 demo.
Same model in all three runs.
Only the harness changes.

    python run_demo.py
    python run_demo.py --no-guardrails
    python run_demo.py --no-tools
"""

import sys
from pathlib import Path

# Let the demo run from its own
# folder without installing a pkg.
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from config import default_config  # noqa
from harness.loop import run        # noqa
from harness.trace import Trace      # noqa
from model import Model              # noqa


# The good task: specific, tied to
# Part 1's refund horror story.
GOOD_TASK = (
    "Customer #1042 says their order "
    "arrived damaged and wants a "
    "refund. Handle it: confirm the "
    "order, check the real refund "
    "policy, and state the refund "
    "amount."
)

# The vague task: no order id, open
# ended — bait for a runaway loop.
VAGUE_TASK = (
    "A customer is unhappy about an "
    "order somewhere. Keep checking "
    "orders until you are completely "
    "sure you have found every "
    "possible problem, then keep "
    "verifying."
)

ALL_TOOLS = [
    "lookup_order",
    "calculate",
    "check_refund_policy",
]


def main():
    args = sys.argv[1:]
    cfg = default_config()

    if "--no-guardrails" in args:
        # Guardrails off + vague task.
        # Only the hard cap of 25 can
        # save the wallet now.
        cfg.guardrails_on = False
        task = VAGUE_TASK
        tools = ALL_TOOLS
        mode = "NO GUARDRAILS"
    elif "--no-tools" in args:
        # Remove the policy tool. The
        # model INVENTS a policy — the
        # Part 1 horror, on purpose.
        task = GOOD_TASK
        tools = [
            "lookup_order",
            "calculate",
        ]
        mode = "NO POLICY TOOL"
    else:
        task = GOOD_TASK
        tools = ALL_TOOLS
        mode = "FULL HARNESS"

    print(f"=== MODE: {mode} ===")
    tr = Trace(cfg)
    model = Model(cfg)
    result = run(
        task, cfg, tr, model,
        tools=tools,
    )
    tr.close(result["summary"])


if __name__ == "__main__":
    main()
