"""THE HORSE — the only file that
talks to the model API. Notice
how small it is."""

import os

from anthropic import Anthropic


def _get_key() -> str:
    key = os.environ.get(
        "ANTHROPIC_API_KEY"
    )
    if not key:
        raise RuntimeError(
            "Set ANTHROPIC_API_KEY "
            "in your environment."
        )
    return key


class Model:
    """Wraps one Anthropic client.

    This file is the horse. All the
    other files are the harness that
    steers it."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.client = Anthropic(
            api_key=_get_key()
        )

    def think(self, msgs, tools,
              system):
        """One turn of thought.

        Returns (resp, usage) where
        usage counts real tokens
        from the API, never a local
        estimate."""
        resp = self.client.messages.create(
            model=self.cfg.model,
            max_tokens=(
                self.cfg
                .max_tokens_per_call
            ),
            system=system,
            tools=tools,
            messages=msgs,
        )
        usage = {
            "in": resp.usage.input_tokens,
            "out": resp.usage.output_tokens,
        }
        return resp, usage
