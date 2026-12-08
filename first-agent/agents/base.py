"""Shared agentic loop for all agents."""

import anthropic
from typing import Callable, Optional, List, Dict, Any
from core.config import MODEL, MAX_ITERATIONS
from core.errors import handle_tool_call

client = anthropic.Anthropic()


def run_agent_loop(
    user_message: str,
    tools: List[Dict],
    execute_tool_fn: Callable,
    system_prompt: Optional[str] = None,
    on_event: Optional[Callable] = None
) -> str:
    """
    Run the agentic loop until stop_reason == "end_turn".

    Args:
        user_message: The user's input message
        tools: List of tool schemas
        execute_tool_fn: Function to execute tools
        system_prompt: Optional system prompt
        on_event: Callback for streaming events (tool_start, tool_result, text, done, error)

    Returns:
        Final text response from the agent

    Conventions:
    - Exits ONLY on stop_reason == "end_turn"
    - MAX_ITERATIONS is a safety valve, not a stop condition
    - Four-category error schema preserved
    """

    messages = [{"role": "user", "content": user_message}]
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        create_kwargs = {
            "model": MODEL,
            "max_tokens": 4096,
            "tools": tools,
            "messages": messages,
        }

        if system_prompt:
            create_kwargs["system"] = system_prompt

        response = client.messages.create(**create_kwargs)

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    if on_event:
                        on_event({"type": "text", "content": block.text})
                        on_event({"type": "done", "result": block.text})
                    return block.text
            if on_event:
                on_event({"type": "done", "result": ""})
            return ""

        if response.stop_reason == "tool_use":
            # 1) append assistant message FIRST
            messages.append({"role": "assistant", "content": response.content})

            # 2) run all tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_result = handle_tool_call(
                        block.name,
                        block.id,
                        block.input,
                        execute_tool_fn,
                        on_event
                    )
                    tool_results.append(tool_result)

            # 3) append tool_results as a single user message
            messages.append({"role": "user", "content": tool_results})

    error_msg = "Error: agent did not complete within the iteration limit"
    if on_event:
        on_event({"type": "error", "message": error_msg})
    return error_msg
