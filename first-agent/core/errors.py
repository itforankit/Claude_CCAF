"""Shared error handling and tool execution utilities."""

import json
from typing import Callable, Optional, Any


def handle_tool_call(
    tool_name: str,
    tool_id: str,
    tool_input: dict,
    execute_tool_fn: Callable,
    on_event: Optional[Callable] = None
) -> dict:
    """
    Execute a tool and return structured error responses.

    Implements four-category error schema:
    - transient: TimeoutError (retryable)
    - permission: PermissionError (not retryable)
    - validation: ValueError (not retryable)
    - internal: Exception (not retryable)

    Calls on_event callbacks:
    - Before execution: {"type": "tool_start", "name": tool_name, "input": tool_input}
    - After execution: {"type": "tool_result", "name": tool_name, "result": content}
    """

    if on_event:
        on_event({"type": "tool_start", "name": tool_name, "input": json.dumps(tool_input)[:100]})

    try:
        content = execute_tool_fn(tool_name, tool_input)
        result = {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        result = {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "transient",
                "isRetryable": True,
                "description": f"Timeout in {tool_name}: {e}",
                "retryAfterMs": 2000
            })
        }

    except PermissionError as e:
        result = {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "permission",
                "isRetryable": False,
                "description": f"Access denied: {e}"
            })
        }

    except ValueError as e:
        result = {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "validation",
                "isRetryable": False,
                "description": f"Invalid input: {e}"
            })
        }

    except Exception as e:
        result = {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "internal",
                "isRetryable": False,
                "description": f"Unexpected error: {e}"
            })
        }

    if on_event:
        on_event({"type": "tool_result", "name": tool_name, "result": result.get("content", "")[:200]})

    return result
