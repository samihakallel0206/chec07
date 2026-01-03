# agent_with_tools.py
# Simple AI Agent with tools + fallback logic (single file)

import math
import ast
import operator
from typing import Any, Tuple

# =========================
# TOOLS
# =========================


class CalculatorError(Exception):
    pass


def _safe_eval(expr: str) -> Any:
    """Safely evaluate arithmetic expressions using ast.

    Supports numeric literals, arithmetic operators and selected math functions.
    """
    allowed_funcs = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}

    operators_map = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
        ast.Mod: operator.mod,
    }

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Num):
            return node.n
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise CalculatorError("Unsupported constant type")
        if isinstance(node, ast.BinOp):
            left = _eval(node.left)
            right = _eval(node.right)
            op_type = type(node.op)
            if op_type in operators_map:
                return operators_map[op_type](left, right)
            raise CalculatorError("Unsupported binary operator")
        if isinstance(node, ast.UnaryOp):
            operand = _eval(node.operand)
            op_type = type(node.op)
            if op_type in operators_map:
                return operators_map[op_type](operand)
            raise CalculatorError("Unsupported unary operator")
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
                if func_name in allowed_funcs:
                    args = [_eval(a) for a in node.args]
                    return allowed_funcs[func_name](*args)
            raise CalculatorError("Unsupported function call")
        raise CalculatorError("Unsupported expression")

    parsed = ast.parse(expr, mode="eval")
    return _eval(parsed)


def calculator(expression: str) -> Any:
    """Calculator tool using safe evaluation.

    Raises CalculatorError on failure.
    """
    try:
        # Allow common phrasing like: "What is sqrt(144) + 5?"
        expr = expression.strip()
        if expr.lower().startswith("what is"):
            expr = expr[7:].strip()
        # Remove trailing question mark
        if expr.endswith("?"):
            expr = expr[:-1]
        return _safe_eval(expr)
    except Exception:
        # As a pragmatic fallback, try a restricted eval with math functions
        try:
            allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
            # also allow common names
            allowed.update({"abs": abs})
            return eval(expr, {"__builtins__": None}, allowed)
        except Exception as e:
            raise CalculatorError(str(e))


def search(query: str, simulate_error: bool = False) -> str:
    """Simulated search tool.

    If `simulate_error` or query contains '404' it will raise TimeoutError to
    simulate a failed tool. Otherwise returns a short or long result depending
    on content to demonstrate confidence-based fallback.
    """
    if simulate_error or "404" in query:
        raise TimeoutError("Simulated search timeout")

    # produce short answer for some queries to trigger confidence fallback
    if "short" in query:
        return "OK"

    return f"Search results: a brief overview about '{query}' with several sentences to be confident."


# =========================
# LLM FALLBACK (SIMULATED)
# =========================


def llm_fallback(prompt: str) -> str:
    """Simulated LLM fallback answer."""
    # Very simple simulated LLM reply
    if "who are you" in prompt.lower():
        return "I am an AI assistant (simulated LLM)."
    return f"[LLM answer] I couldn't use a tool reliably; here's an answer to: {prompt}"


# =========================
# AGENT LOGIC
# =========================


def agent(user_input: str) -> Tuple[str, str]:
    """Decide which tool to use, run it, and fallback to LLM on failure.

    Returns (answer, route) where route is one of: 'Calculator', 'Search',
    'Fallback (LLM)', or 'Direct LLM'.
    """
    text = user_input.strip()

    # Heuristics: math question if it contains digits or math words
    math_indicators = any(ch.isdigit() for ch in text) or any(w in text.lower() for w in ["sqrt", "pow", "^"])
    search_indicators = text.lower().startswith("search")

    # Try Calculator when math detected
    if math_indicators:
        try:
            result = calculator(text)
            return str(result), "Calculator"
        except Exception as e:
            # Tool failed → fallback
            return llm_fallback(text), "Fallback (LLM)"

    # Try Search when user explicitly asks
    if search_indicators:
        try:
            # allow directive like: "search <query>"
            query = text[len("search"):].strip()
            # simulate an error if user included the token 'simulate_error'
            simulate_error = "simulate_error" in query or "404" in query
            result = search(query, simulate_error=simulate_error)

            # Confidence-based fallback: if result too short, fallback
            if len(result) < 20:
                raise ValueError("Low confidence from search tool")

            return result, "Search"
        except Exception:
            return llm_fallback(text), "Fallback (LLM)"

    # Otherwise answer directly with the (simulated) LLM
    return llm_fallback(text), "Direct LLM"


# =========================
# TESTS / DEMO
# =========================


def run_tests():
    tests = [
        # requires calculator
        "What is sqrt(144) + 5?",
        # simulate search error -> fallback
        "search 404 test",
        # direct LLM
        "Who are you?",
        # search that is confident
        "search Tell me something about Tunisia",
        # search that returns short answer -> fallback by confidence
        "search short summary",
    ]

    for t in tests:
        answer, route = agent(t)
        print(f"Input  : {t}")
        print(f"Answer : {answer}")
        print(f"Route  : {route}")
        print("-" * 60)


if __name__ == "__main__":
    run_tests()
