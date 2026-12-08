"""
EXERCISE 1: TASK MANAGER AGENT - TEMPLATE

Fill in all the ### TODO ### sections to create a working agent.

Instructions:
1. Read the comments carefully
2. Follow the step-by-step guide in EXERCISE_1_GUIDED.md
3. Fill in each TODO
4. Run: python exercise_1_template.py
5. Test your agent!

Don't worry about understanding everything perfectly yet.
Just follow the guide and fill in the blanks!
"""

# ============================================================================
# PART 1: IMPORTS
# ============================================================================
# TODO: Add these two imports
# import anthropic
# import json


# ============================================================================
# PART 2: SETUP
# ============================================================================
# TODO: Uncomment and fill these in
# client = anthropic.Anthropic()
# MODEL = "claude-haiku-4-5"


# ============================================================================
# PART 3: SYSTEM PROMPT
# ============================================================================
# TODO: Write a system prompt for a Task Manager agent
# It should describe how the agent should behave
#
# SYSTEM_PROMPT = """
# You are a helpful task manager assistant. Your job is to:
# [TODO: Fill in what the agent does]
#
# Always:
# [TODO: Fill in how the agent should behave]
# """


# ============================================================================
# PART 4: TOOL DEFINITIONS
# ============================================================================
# TODO: Create tool definitions for:
# 1. add_task - Add a new task
# 2. list_tasks - Show all tasks
# 3. mark_complete - Mark task as done
# 4. delete_task - Delete a task
#
# tools = [
#     {
#         "name": "add_task",
#         "description": (
#             "Add a new task. "
#             "Call when user says 'add', 'create', 'new task'. "
#             "Do NOT use for other commands. "
#             "Returns confirmation with task ID."
#         ),
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "task": {
#                     "type": "string",
#                     "description": "The task to add"
#                 }
#             },
#             "required": ["task"]
#         }
#     },
#     # TODO: Add list_tasks tool
#     # TODO: Add mark_complete tool
#     # TODO: Add delete_task tool
# ]


# ============================================================================
# PART 5: MOCK DATA
# ============================================================================
# TODO: Uncomment and use this for storing tasks
# tasks = {}  # Will store: {task_id: {"title": "...", "done": False}}


# ============================================================================
# PART 6: EXECUTE_TOOL FUNCTION
# ============================================================================
# TODO: Implement this function
# def execute_tool(tool_name: str, tool_input: dict) -> str:
#     """
#     Execute a tool and return the result as JSON.
#     """
#
#     if tool_name == "add_task":
#         # TODO: Get task from input
#         # TODO: Validate task is not empty
#         # TODO: Create new task ID
#         # TODO: Add to tasks dict
#         # TODO: Return success response
#         pass
#
#     elif tool_name == "list_tasks":
#         # TODO: Return all tasks
#         pass
#
#     elif tool_name == "mark_complete":
#         # TODO: Get task_id from input
#         # TODO: Find the task
#         # TODO: Mark as done
#         # TODO: Return success
#         pass
#
#     elif tool_name == "delete_task":
#         # TODO: Get task_id from input
#         # TODO: Delete from tasks
#         # TODO: Return success
#         pass
#
#     raise ValueError(f"Unknown tool: {tool_name}")


# ============================================================================
# PART 7: ERROR HANDLER
# ============================================================================
# TODO: Implement this function
# def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
#     """Handle tool calls safely."""
#
#     print(f"  → Calling: {tool_name}")
#
#     try:
#         # TODO: Call execute_tool
#         # TODO: Return success response
#         pass
#
#     except ValueError as e:
#         # TODO: Return validation error
#         pass
#
#     except Exception as e:
#         # TODO: Return internal error
#         pass


# ============================================================================
# PART 8: THE AGENTIC LOOP
# ============================================================================
# TODO: Implement this function
# def run_task_manager(user_message: str) -> str:
#     """Main agent function."""
#
#     print("\n📝 Task Manager Agent Starting...\n")
#
#     # TODO: Initialize messages list
#     # TODO: Set MAX_ITERATIONS to 50
#     # TODO: Create iteration counter
#
#     # TODO: Create main loop (while iteration < MAX_ITERATIONS)
#     #   TODO: Call client.messages.create()
#     #   TODO: Check if stop_reason == "end_turn"
#     #     TODO: Extract and return text
#     #   TODO: Check if stop_reason == "tool_use"
#     #     TODO: Add assistant message to history
#     #     TODO: Execute all tools
#     #     TODO: Add tool results to history
#     #     TODO: Loop back
#
#     # TODO: Return error if MAX_ITERATIONS reached


# ============================================================================
# PART 9: MAIN ENTRY POINT
# ============================================================================
# TODO: Implement main function
# if __name__ == "__main__":
#     print("=" * 70)
#     print("TASK MANAGER AGENT - EXERCISE 1")
#     print("=" * 70)
#
#     # TODO: Test your agent with a user message
#     # For example: "Add a task to buy milk"
#     user_message = "TODO: Add your test message here"
#
#     result = run_task_manager(user_message)
#
#     print("\n" + "=" * 70)
#     print("RESPONSE:")
#     print("=" * 70)
#     print(result)


# ============================================================================
# NEXT STEPS
# ============================================================================
# 1. Read EXERCISE_1_GUIDED.md for step-by-step instructions
# 2. Follow the guide and fill in each TODO
# 3. Test your agent with: python exercise_1_template.py
# 4. If stuck, check: solutions/exercise_1_solution.py
# 5. When done, move to EXERCISE 2!
#
# YOU GOT THIS! 🚀
# ============================================================================
