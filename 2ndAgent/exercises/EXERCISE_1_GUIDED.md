# ✏️ Exercise 1: Guided Learning - Build a Task Manager Agent

**Difficulty:** Beginner ⭐

**Time:** 30-45 minutes

**What You'll Learn:**
- How to create tool definitions
- How to implement tool functions
- How to build an agentic loop
- How to handle errors properly

---

## 📋 Project: Task Manager Agent

An agent that helps you manage your to-do list.

**What it can do:**
- Add tasks
- List all tasks
- Mark tasks as done
- Delete tasks

---

## 🎯 Your Task

Fill in the blanks (marked with `### TODO ###`) in the template to create a working Task Manager Agent.

**Template File:** `exercises/exercise_1_template.py`

---

## 📝 Step-by-Step Guide

### Step 1: Understand the Structure

The template has these sections (in order):

1. **Imports** - Libraries to import
2. **Setup** - Client and model
3. **System Prompt** - How agent behaves
4. **Tool Definitions** - Tools available
5. **Execute Tool** - What tools do
6. **Error Handler** - Handle errors safely
7. **The Loop** - Main agent logic
8. **Main** - Example usage

### Step 2: Fill the Imports

**What to do:**
```python
# TODO: Import anthropic and json
import anthropic
import json
```

**Why:** We need Anthropic SDK for Claude and json for data

### Step 3: Fill the Setup

**What to do:**
```python
# TODO: Create client and set model
client = anthropic.Anthropic()
MODEL = "claude-haiku-4-5"
```

### Step 4: Fill the System Prompt

**What to do:**
Write a system prompt that describes how the Task Manager Agent should behave.

**Example:**
```python
SYSTEM_PROMPT = """You are a helpful task manager assistant. Your job is to:

1. Help users add tasks to their list
2. Show them all their tasks
3. Mark tasks as complete
4. Delete tasks they don't need

Always:
- Confirm when a task is added
- Show task IDs clearly
- Be encouraging
"""
```

### Step 5: Fill the Tool Definitions

**What to do:**
Create tools for:
1. `add_task` - Add a new task
2. `list_tasks` - Show all tasks
3. `mark_complete` - Mark task as done
4. `delete_task` - Delete a task

**Template for each:**
```python
{
    "name": "add_task",
    "description": (
        "Add a new task to the list. "
        "Call when user says 'add', 'create', 'new task'. "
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
}
```

### Step 6: Implement Execute Tool

**What to do:**
Complete the `execute_tool` function.

**Mock Data to Use:**
```python
# TODO: Add this at top of function
tasks = {
    1: {"title": "Example task", "done": False}
}
```

**For each tool:**
```python
if tool_name == "add_task":
    task = tool_input.get("task", "")
    if not task:
        raise ValueError("task is required")
    
    # Add to tasks dict
    task_id = max(tasks.keys()) + 1 if tasks else 1
    tasks[task_id] = {"title": task, "done": False}
    
    return json.dumps({
        "status": "success",
        "task_id": task_id,
        "message": f"Task added: {task}"
    })
```

### Step 7: Fill Error Handler

**What to do:**
Implement `handle_tool_call` function

**Use this template:**
```python
def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    print(f"  → Calling: {tool_name}")
    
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
        print(f"  ✗ Error: {e}")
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
```

### Step 8: Implement the Loop

**What to do:**
Complete the `run_task_manager` function.

**Key parts:**
```python
def run_task_manager(user_message: str) -> str:
    # TODO: Initialize messages
    messages = [{"role": "user", "content": user_message}]
    
    # TODO: Set loop limit
    MAX_ITERATIONS = 50
    iteration = 0
    
    # TODO: Main loop
    while iteration < MAX_ITERATIONS:
        iteration += 1
        
        # TODO: Call Claude
        response = client.messages.create(
            model=MODEL,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages
        )
        
        # TODO: Check if done
        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
        
        # TODO: Handle tool use
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = handle_tool_call(block.name, block.id, block.input)
                    tool_results.append(result)
            
            messages.append({"role": "user", "content": tool_results})
    
    return "Error: Too many iterations"
```

---

## 🧪 Testing Your Code

### Run your agent:
```bash
cd /Users/ankitsinghal/AI_workspace/Claude_CCAF/2ndAgent
python exercises/exercise_1_template.py
```

### Test cases to try:
```
1. "Add a task to buy milk"
2. "Show me my tasks"
3. "Mark task 1 as complete"
4. "Delete task 1"
```

---

## ✅ Success Criteria

Your agent is working if:

✓ It adds tasks when you ask  
✓ It shows task list when requested  
✓ It marks tasks as complete  
✓ It deletes tasks  
✓ It handles errors properly  
✓ It doesn't loop infinitely  

---

## 🐛 Common Issues

### "ModuleNotFoundError: No module named 'anthropic'"
**Fix:**
```bash
pip install anthropic
```

### "No API key set"
**Fix:**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Agent loops forever
**Fix:** Check MAX_ITERATIONS is set to 50

### Tool not being called
**Fix:** Check tool description is clear and specific

---

## 📚 Reference

- Learning Guide: `../LEARNING_GUIDE.md`
- Example Agent: `../math_tutor_agent.py`
- Solution: `solutions/exercise_1_solution.py`

---

## 🎓 What You'll Learn

After completing this exercise, you'll understand:

✓ How to structure an agent  
✓ How to define tools  
✓ How the agentic loop works  
✓ How to handle errors  
✓ How to test an agent  

---

**Ready? Let's start coding!**

Open `exercises/exercise_1_template.py` and begin filling in the TODOs. 🚀

