"""THE TRACES — the tools.
Straps that connect horsepower
to the actual load."""

import ast
import json
import operator
from pathlib import Path


# A tool registry: name -> (fn,
# schema). register() adds to it.
REGISTRY = {}


def register(name, schema):
    """Decorator: add a tool fn
    to the registry."""
    def wrap(fn):
        REGISTRY[name] = (fn, schema)
        return fn
    return wrap


def tool_schemas(names=None):
    """Anthropic-format schemas for
    the tools we expose this run."""
    if names is None:
        names = REGISTRY.keys()
    return [
        REGISTRY[n][1]
        for n in names
        if n in REGISTRY
    ]


def run_tool(name, args):
    """Execute a tool. Errors come
    back as STRINGS to the model —
    feedback, not a crash. Let the
    horse feel the rein."""
    if name not in REGISTRY:
        return f"error: no tool {name}"
    fn = REGISTRY[name][0]
    try:
        return fn(**args)
    except Exception as e:
        return f"error: {e}"


# --- demo tool: order lookup ---

_DATA = (
    Path(__file__).parent.parent
    / "demo" / "data" / "orders.json"
)

_ORDER_SCHEMA = {
    "name": "lookup_order",
    "description": (
        "Look up one order by its "
        "id. Returns status, amount "
        "and date."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string"
            }
        },
        "required": ["order_id"],
    },
}


@register("lookup_order",
          _ORDER_SCHEMA)
def lookup_order(order_id):
    orders = json.loads(
        _DATA.read_text()
    )
    row = orders.get(str(order_id))
    if not row:
        return (
            f"error: order "
            f"{order_id} not found"
        )
    return json.dumps(row)


# --- demo tool: safe calculator ---

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def _eval(node):
    # ast walk, NOT eval() — the
    # one-line security beat.
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](
            _eval(node.left),
            _eval(node.right),
        )
    if isinstance(node, ast.UnaryOp):
        return _OPS[type(node.op)](
            _eval(node.operand)
        )
    raise ValueError("unsafe expr")


_CALC_SCHEMA = {
    "name": "calculate",
    "description": (
        "Evaluate simple arithmetic, "
        "e.g. '89.90 * 1'."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string"
            }
        },
        "required": ["expression"],
    },
}


@register("calculate", _CALC_SCHEMA)
def calculate(expression):
    tree = ast.parse(
        expression, mode="eval"
    )
    return str(_eval(tree.body))


# --- demo tool: refund policy ---
# The tool that prevents the
# hallucinated-policy horror story.

_POLICY_SCHEMA = {
    "name": "check_refund_policy",
    "description": (
        "Return the shop's REAL "
        "refund policy text."
    ),
    "input_schema": {
        "type": "object",
        "properties": {},
    },
}


@register("check_refund_policy",
          _POLICY_SCHEMA)
def check_refund_policy():
    return (
        "Damaged items: full refund "
        "within 30 days of delivery. "
        "Customer keeps the item; no "
        "return shipping required."
    )
