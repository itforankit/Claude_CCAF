"""
MATH TUTOR AGENT - A Simple Agent for Learning

This is a beginner-friendly agent that explains math concepts and solves problems.
Perfect for learning how agents work!

What This Agent Does:
- Answers math questions
- Explains concepts step-by-step
- Solves problems with explanations
- Provides learning resources

Features:
✓ Simple (only 1 tool!)
✓ Well-commented (easy to understand)
✓ Based on course conventions
✓ Perfect for practice

Learning Path:
1. Read through this file carefully
2. Understand each part
3. Try the exercises
4. Build your own agent!
"""

# ============================================================================
# PART 1: IMPORTS
# ============================================================================
# These are libraries we need to import

import anthropic  # Main Anthropic SDK
import json      # For working with JSON data

# ============================================================================
# PART 2: SETUP
# ============================================================================
# Initialize the Anthropic client and set model

client = anthropic.Anthropic()
# This creates a connection to Anthropic API
# It automatically reads ANTHROPIC_API_KEY from environment

MODEL = "claude-haiku-4-5"
# We use haiku-4-5 because it's:
# ✓ Fast
# ✓ Cheap
# ✓ Perfect for learning
# ✓ Course convention

# ============================================================================
# PART 3: SYSTEM PROMPT
# ============================================================================
# This tells Claude HOW to behave

SYSTEM_PROMPT = """You are a friendly math tutor. Your job is to:

1. Explain math concepts clearly
2. Solve problems step-by-step
3. Provide learning tips
4. Give examples when needed

Always:
- Break down complex problems
- Explain WHY, not just WHAT
- Provide practice problems
- Encourage the learner
- Ask if they understand

Style: Friendly, encouraging, clear"""

# ============================================================================
# PART 4: TOOL DEFINITIONS
# ============================================================================
# Tools are functions the AI can call to help answer questions

tools = [
    {
        "name": "solve_math_problem",
        "description": (
            "Solve a math problem or answer a math question. "
            "Call this when the user asks for a solution. "
            "Do NOT use this for philosophical questions. "
            "Returns the solution with step-by-step explanation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "problem": {
                    "type": "string",
                    "description": "The math problem to solve (e.g., '2x + 5 = 15')"
                },
                "include_steps": {
                    "type": "boolean",
                    "description": "Should we show step-by-step solution? (default: true)"
                }
            },
            "required": ["problem"]  # Only "problem" is required
        }
    }
]

# ============================================================================
# PART 5: EXECUTE_TOOL FUNCTION
# ============================================================================
# This function DOES the work when Claude calls a tool

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """
    Execute a tool and return the result as a JSON string.

    Parameters:
    - tool_name: Name of the tool to call (e.g., "solve_math_problem")
    - tool_input: Input parameters for the tool (dict)

    Returns:
    - JSON string with the result
    """

    if tool_name == "solve_math_problem":
        # 1. GET INPUT
        problem = tool_input.get("problem", "")
        include_steps = tool_input.get("include_steps", True)

        # 2. VALIDATE INPUT
        if not problem:
            raise ValueError("problem is required")

        # 3. DO THE WORK
        # This is a MOCK implementation - in reality, you'd use a math library
        # For now, we just return an example response

        result = {
            "problem": problem,
            "solution": f"Solution to: {problem}",
            "steps": [
                "Step 1: Identify what we're looking for",
                "Step 2: Set up the equation",
                "Step 3: Solve using algebra",
                "Step 4: Check the answer"
            ] if include_steps else [],
            "explanation": "This is a step-by-step solution"
        }

        # 4. RETURN AS JSON
        return json.dumps(result)

    # If tool is not recognized
    raise ValueError(f"Unknown tool: {tool_name}")


# ============================================================================
# PART 6: ERROR HANDLER (Four-Category Schema)
# ============================================================================
# This handles errors safely using the 4-category error schema

def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    """
    Handle tool calls safely with proper error handling.

    Four categories:
    1. transient - Can retry (network timeout)
    2. permission - Cannot retry (access denied)
    3. validation - Cannot retry (bad input)
    4. internal - Cannot retry (unexpected error)
    """

    print(f"  → Calling tool: {tool_name}")

    try:
        # TRY to execute the tool
        content = execute_tool(tool_name, tool_input)
        print(f"  ← Success")
        return {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        # Transient error (can retry)
        print(f"  ✗ Timeout: {e}")
        return {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "transient",
                "isRetryable": True,
                "description": f"Timeout: {e}",
                "retryAfterMs": 2000
            })
        }

    except PermissionError as e:
        # Permission error (cannot retry)
        print(f"  ✗ Permission denied: {e}")
        return {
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
        # Validation error (bad input)
        print(f"  ✗ Invalid input: {e}")
        return {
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
        # Unexpected error
        print(f"  ✗ Internal error: {e}")
        return {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "internal",
                "isRetryable": False,
                "description": f"Unexpected error: {e}"
            })
        }


# ============================================================================
# PART 7: THE AGENTIC LOOP
# ============================================================================
# This is where the magic happens!
# The agent loops until Claude says "stop" (stop_reason == "end_turn")

def run_tutor(user_message: str) -> str:
    """
    Run the Math Tutor Agent.

    How it works:
    1. Send user message to Claude
    2. Claude responds (might call a tool)
    3. If Claude calls a tool, we execute it
    4. Send results back to Claude
    5. Loop until Claude says "end_turn"

    Parameters:
    - user_message: What the user asks

    Returns:
    - Final response from Claude
    """

    print("\n📚 Math Tutor Agent Starting...\n")

    # 1. INITIALIZE MESSAGE HISTORY
    messages = [
        {"role": "user", "content": user_message}
    ]
    # This is the conversation history. We'll add to it as we go.

    # 2. SAFETY VALVE
    MAX_ITERATIONS = 50
    # This prevents infinite loops. After 50 iterations, we stop.
    iteration = 0

    # 3. THE MAIN LOOP
    while iteration < MAX_ITERATIONS:
        iteration += 1
        print(f"[Iteration {iteration}]")

        # 4. CALL CLAUDE API
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=tools,          # Our tool definitions
            messages=messages,    # Conversation history
        )
        # Claude either:
        # - Responds with text (stop_reason == "end_turn")
        # - Wants to call a tool (stop_reason == "tool_use")

        # 5. CHECK IF DONE
        if response.stop_reason == "end_turn":
            # ✅ Claude is done! Extract and return final message.
            print("✓ Agent completed successfully\n")
            for block in response.content:
                if block.type == "text":
                    return block.text
            return "No response"

        # 6. TOOL CALL
        if response.stop_reason == "tool_use":
            # Claude wants to call a tool. Let's do it.

            # Step A: Add Claude's response (her tool call) to history
            messages.append({"role": "assistant", "content": response.content})

            # Step B: Execute all tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    # Call our tool handler
                    result = handle_tool_call(
                        block.name,
                        block.id,
                        block.input
                    )
                    tool_results.append(result)

            # Step C: Add tool results back to history
            messages.append({"role": "user", "content": tool_results})
            # The loop continues - Claude sees the tool results and responds

    # 7. SAFETY VALVE TRIGGERED
    return "Error: Agent did not complete within iteration limit"


# ============================================================================
# PART 8: MAIN ENTRY POINT
# ============================================================================
# This runs when you execute the script directly

if __name__ == "__main__":
    # Example usage
    user_question = "Solve: 2x + 5 = 15. Then explain algebra to me."

    print("=" * 70)
    print("MATH TUTOR AGENT - SIMPLE LEARNING EXAMPLE")
    print("=" * 70)

    result = run_tutor(user_question)

    print("\n" + "=" * 70)
    print("FINAL RESPONSE:")
    print("=" * 70)
    print(result)
