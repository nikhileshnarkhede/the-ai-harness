"""THE DIALS — every safety
number in one place. Each dial
maps to one Part 1 incident."""

from dataclasses import dataclass


# Current model strings (2026):
#   claude-sonnet-4-6  (specced)
#   claude-sonnet-5    (newer)
# It lives here, never hardcoded,
# so a reader swaps it in one line.


@dataclass
class Config:
    # THE HORSE
    model: str = "claude-sonnet-4-6"

    # REINS & BIT — loop stops
    max_iterations: int = 10

    # SAFETY CATCHES — budgets
    max_tokens_per_call: int = 1000
    max_total_tokens: int = 20000
    max_cost_usd: float = 0.50
    max_tool_retries: int = 2

    # Absolute ceiling that holds
    # even with guardrails OFF.
    hard_iteration_cap: int = 25

    # BLINKERS — context window
    context_max_messages: int = 20
    max_tool_result_chars: int = 2000

    # THE LOGBOOK — cross-run notes
    memory_path: str = "memory.json"

    # DRIVER'S HANDS — trace output
    trace_dir: str = "traces"

    # The demo's kill switch.
    guardrails_on: bool = True

    # Rough Sonnet price per token,
    # USD. Only for the cost dial;
    # readers should verify current
    # pricing before trusting it.
    in_price: float = 3.0 / 1_000_000
    out_price: float = 15.0 / 1_000_000


def default_config() -> Config:
    return Config()
