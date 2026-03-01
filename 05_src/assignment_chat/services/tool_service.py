"""Function-calling tool service.

Provides simple tools that the assistant can invoke. This satisfies the "third
service" requirement by using function-calling style utilities.
"""
from datetime import datetime, timezone
from typing import Dict, Any


def get_current_time(tz: str = "UTC") -> Dict[str, Any]:
    # Simple time tool; tz is accepted but not parsed in this lightweight example
    now = datetime.now(timezone.utc)
    return {"time_utc": now.isoformat(), "tz_requested": tz}


def echo_tool(text: str) -> str:
    return f"ECHO: {text}"
