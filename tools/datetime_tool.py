"""
DateTime tool — gives the agent access to the current date and time.
"""

from langchain.tools import tool
from datetime import datetime


@tool
def get_current_datetime(format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Get the current date and time.
    Optionally provide a format string (default: '%Y-%m-%d %H:%M:%S').
    Use this when the user asks about the current date or time.
    """
    try:
        return datetime.now().strftime(format)
    except Exception as e:
        return f"Error getting datetime: {e}"
