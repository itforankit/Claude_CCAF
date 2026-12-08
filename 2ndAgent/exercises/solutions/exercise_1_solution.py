"""
EXERCISE 1 SOLUTION - Task Manager Agent

Compare this with your work to see what you did right!

Remember:
- It's okay if your code looks different
- As long as it works, that's what matters!
- Understanding the concepts is more important than exact syntax
"""

import anthropic
import json

client = anthropic.Anthropic()
MODEL = "claude-haiku-4-5"

SYSTEM_PROMPT = """You are a helpful task manager assistant. Your job is to:

1. Help users add tasks to their list
2. Show them all their tasks
3. Mark tasks as complete
4. Delete tasks they don't need

Always:
- Confirm when a task is added with its ID
- Show tasks in a clear format
- Be encouraging and supportive
- Remember all tasks in the list"""

tools = [
    {
        "name": "add_task",
        "description": (
            "Add a new task to the list. "
            "Call when user says 'add', 'create', 'new task', or similar. "
            "Do NOT use for other commands. "
            "Returns confirmation with task ID."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "task": {
                    "type": "string",
                    "description": "The task to add (e.g., 'Buy groceries')"
                }
            },
            "required": ["task"]
        }
    },
    {
        "name": "list_tasks",
        "description": (
            "Show all tasks in the list. "
            "Call when user asks to 'see tasks', 'show list', 'what tasks', etc. "
            "Do NOT use for adding or deleting. "
            "Returns all tasks with their IDs and status."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "mark_complete",
        "description": (
            "Mark a task as complete/done. "
            "Call when user says 'done', 'complete', 'finish', etc. "
            "Do NOT use for other commands. "
            "Returns confirmation that task is marked done."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "The ID of the task to mark done"
                }
            },
            "required": ["task_id"]
        }
    },
    {
        "name": "delete_task",
        "description": (
            "Delete a task from the list. "
            "Call when user says 'delete', 'remove', 'trash', etc. "
            "Do NOT use for marking complete. "
            "Returns confirmation that task is deleted."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "The ID of the task to delete"
                }
            },
            "required": ["task_id"]
        }
    }
]

# Mock data to store tasks
tasks = {}


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a tool and return the result as JSON."""

    if tool_name == "add_task":
        task = tool_input.get("task", "")

        if not task:
            raise ValueError("task is required")

        # Create new task ID
        task_id = max(tasks.keys()) + 1 if tasks else 1
        tasks[task_id] = {"title": task, "done": False}

        return json.dumps({
            "status": "success",
            "task_id": task_id,
            "message": f"✓ Task added: {task} (ID: {task_id})"
        })

    elif tool_name == "list_tasks":
        if not tasks:
            return json.dumps({
                "status": "success",
                "tasks": [],
                "message": "No tasks yet. Add one to get started!"
            })

        task_list = []
        for task_id, task_data in sorted(tasks.items()):
            status = "✓" if task_data["done"] else "○"
            task_list.append({
                "id": task_id,
                "title": task_data["title"],
                "done": task_data["done"],
                "display": f"{status} Task {task_id}: {task_data['title']}"
            })

        return json.dumps({
            "status": "success",
            "tasks": task_list,
            "message": f"You have {len(tasks)} task(s)"
        })

    elif tool_name == "mark_complete":
        task_id = tool_input.get("task_id")

        if task_id not in tasks:
            raise ValueError(f"Task {task_id} not found")

        tasks[task_id]["done"] = True

        return json.dumps({
            "status": "success",
            "task_id": task_id,
            "message": f"✓ Task {task_id} marked as complete!"
        })

    elif tool_name == "delete_task":
        task_id = tool_input.get("task_id")

        if task_id not in tasks:
            raise ValueError(f"Task {task_id} not found")

        deleted_title = tasks[task_id]["title"]
        del tasks[task_id]

        return json.dumps({
            "status": "success",
            "task_id": task_id,
            "message": f"✗ Deleted: {deleted_title}"
        })

    raise ValueError(f"Unknown tool: {tool_name}")


def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    """Handle tool calls safely with proper error handling."""

    print(f"  → Calling tool: {tool_name}")

    try:
        content = execute_tool(tool_name, tool_input)
        print(f"  ← Success")
        return {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except ValueError as e:
        print(f"  ✗ Invalid input: {e}")
        return {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "validation",
                "isRetryable": False,
                "description": str(e)
            })
        }

    except Exception as e:
        print(f"  ✗ Internal error: {e}")
        return {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "internal",
                "isRetryable": False,
                "description": str(e)
            })
        }


def run_task_manager(user_message: str) -> str:
    """Main task manager agent function."""

    print("\n📝 Task Manager Agent Starting...\n")

    messages = [{"role": "user", "content": user_message}]
    MAX_ITERATIONS = 50
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1
        print(f"[Iteration {iteration}]")

        response = client.messages.create(
            model=MODEL,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages
        )

        if response.stop_reason == "end_turn":
            print("✓ Agent completed successfully\n")
            for block in response.content:
                if block.type == "text":
                    return block.text
            return "No response"

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = handle_tool_call(block.name, block.id, block.input)
                    tool_results.append(result)

            messages.append({"role": "user", "content": tool_results})

    return "Error: Agent did not complete within iteration limit"


if __name__ == "__main__":
    print("=" * 70)
    print("TASK MANAGER AGENT - EXERCISE 1 SOLUTION")
    print("=" * 70)

    # Test cases
    test_message = "Add a task to buy groceries, then show me all tasks"

    result = run_task_manager(test_message)

    print("=" * 70)
    print("FINAL RESPONSE:")
    print("=" * 70)
    print(result)
