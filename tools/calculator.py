"""
Calculator tool — lets the agent evaluate math expressions safely.
"""

from langchain.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Evaluate a mathematical expression and return the result.
    Input should be a valid Python math expression, e.g. '2 + 2' or '10 * (3 + 4)'.
    """
    try:
        # Restrict to safe math operations only
        allowed_names = {
            k: v for k, v in __import__("math").__dict__.items()
            if not k.startswith("_")
        }
        result = eval(expression, {"__builtins__": {}}, allowed_names)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"
