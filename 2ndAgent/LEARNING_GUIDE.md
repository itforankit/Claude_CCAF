# 🎓 Agent Development Learning Guide for Freshers

**Welcome!** This guide teaches you how to build agents from scratch.

---

# 📚 Table of Contents

1. [Core Concepts](#core-concepts)
2. [Anatomy of an Agent](#anatomy-of-an-agent)
3. [How the Agentic Loop Works](#how-the-agentic-loop-works)
4. [Building Your First Agent](#building-your-first-agent)
5. [Common Patterns](#common-patterns)
6. [Exercises](#exercises)

---

# 1. Core Concepts

## What is an Agent?

An agent is a program that:
1. Takes user input
2. Calls Claude API
3. Claude might ask to use tools
4. Agent executes tools
5. Loops until Claude says "done"

```
User Input
    ↓
Claude API Call
    ↓
Does Claude want to use tools?
    ├─ No  → Return response (DONE)
    └─ Yes → Execute tools & loop back
```

## What are Tools?

Tools are functions that agents can call to get information or do work.

**Examples:**
- `search_web` - Search the internet
- `solve_math_problem` - Solve a math problem
- `read_file` - Read a file
- `send_email` - Send an email

## The Agentic Loop

```
┌─────────────────────────────────────┐
│  User: "Solve this problem"         │
└─────────────────────────────────────┘
            ↓
┌─────────────────────────────────────┐
│  Call Claude API with:              │
│  - User message                     │
│  - Available tools                  │
│  - Conversation history             │
└─────────────────────────────────────┘
            ↓
        Does Claude
        want to call
        a tool?
         /    \
       NO      YES
       /         \
      ↓           ↓
   RETURN    Execute Tool
   RESPONSE       ↓
              Add Result
              to History
              (loop back)
```

---

# 2. Anatomy of an Agent

Every agent has these parts:

### Part 1: Imports
```python
import anthropic
import json

client = anthropic.Anthropic()
MODEL = "claude-haiku-4-5"
```

### Part 2: System Prompt
```python
SYSTEM_PROMPT = """You are a helpful assistant that..."""
```
This tells Claude how to behave.

### Part 3: Tool Definitions
```python
tools = [
    {
        "name": "my_tool",
        "description": "What it does",
        "input_schema": {
            # JSON Schema defining inputs
        }
    }
]
```

### Part 4: Execute Tool
```python
def execute_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "my_tool":
        # Do something
        return json.dumps(result)
```

### Part 5: Error Handler
```python
def handle_tool_call(tool_name, tool_id, tool_input) -> dict:
    try:
        content = execute_tool(...)
        return {"type": "tool_result", ...}
    except ValueError as e:
        # Handle error properly
```

### Part 6: The Loop
```python
def run_agent(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    
    while iteration < MAX_ITERATIONS:
        response = client.messages.create(...)
        
        if response.stop_reason == "end_turn":
            return final_text
        
        if response.stop_reason == "tool_use":
            # Execute tools and loop
```

---

# 3. How the Agentic Loop Works

## Example: Math Tutor Agent

### Iteration 1: User Asks Question
```
User: "Solve: 2x + 5 = 15"

Agent sends to Claude:
{
  "model": "claude-haiku-4-5",
  "messages": [
    {"role": "user", "content": "Solve: 2x + 5 = 15"}
  ],
  "tools": [
    {
      "name": "solve_math_problem",
      "description": "Solve a math problem",
      ...
    }
  ]
}

Claude thinks: "I need to solve this math problem"
Claude decides: "Call solve_math_problem tool"

Response:
{
  "stop_reason": "tool_use",
  "content": [
    {
      "type": "tool_use",
      "id": "tool_123",
      "name": "solve_math_problem",
      "input": {"problem": "2x + 5 = 15"}
    }
  ]
}
```

### Iteration 2: Execute Tool
```
Agent sees tool_use, executes:
solve_math_problem("2x + 5 = 15")

Returns:
{
  "solution": "x = 5",
  "steps": ["Subtract 5 from both sides", "Divide by 2"]
}

Agent adds to message history:
{
  "role": "assistant",
  "content": [tool_use_block]
}

{
  "role": "user",
  "content": [tool_result_block]
}
```

### Iteration 3: Claude Responds
```
Claude sees the tool result and responds:
"Great! So the solution is x = 5.

Here's how we solved it:
1. Start: 2x + 5 = 15
2. Subtract 5: 2x = 10
3. Divide by 2: x = 5

This is linear algebra..."

Response:
{
  "stop_reason": "end_turn",
  "content": [
    {
      "type": "text",
      "text": "Great! So the solution is x = 5..."
    }
  ]
}
```

### Iteration 3: Return Result
```
Agent sees "end_turn":
- Extract text from response
- Return to user

Done! ✓
```

---

# 4. Building Your First Agent

## Step 1: Define Your Agent's Purpose

Ask yourself:
- **What** will this agent do?
- **What** tools does it need?
- **How** should it behave?

**Example:**
```
Name: Weather Assistant
Purpose: Answer weather questions
Tools: 
  - get_weather_today
  - get_forecast
Behavior: Friendly, helpful, accurate
```

## Step 2: Create Tool Schemas

A tool schema tells Claude:
- **Name**: What it's called
- **Description**: What it does
- **Inputs**: What parameters it takes

**Template:**
```python
{
    "name": "my_tool",
    "description": (
        "What this tool does. "
        "Call when [situation]. "
        "Do NOT use for [wrong use]. "
        "Returns [what you get back]."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "What is param1?"
            }
        },
        "required": ["param1"]  # Required parameters
    }
}
```

## Step 3: Implement Tool Functions

```python
def execute_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "my_tool":
        # 1. Get inputs
        param1 = tool_input.get("param1", "")
        
        # 2. Validate
        if not param1:
            raise ValueError("param1 is required")
        
        # 3. Do the work
        result = do_something(param1)
        
        # 4. Return as JSON
        return json.dumps(result)
    
    raise ValueError(f"Unknown tool: {tool_name}")
```

## Step 4: Build the Loop

```python
def run_my_agent(user_message: str) -> str:
    # 1. Initialize
    messages = [{"role": "user", "content": user_message}]
    MAX_ITERATIONS = 50
    iteration = 0
    
    # 2. Loop
    while iteration < MAX_ITERATIONS:
        iteration += 1
        
        # 3. Call Claude
        response = client.messages.create(
            model=MODEL,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages
        )
        
        # 4. Check response
        if response.stop_reason == "end_turn":
            # Extract text and return
            for block in response.content:
                if block.type == "text":
                    return block.text
        
        # 5. Handle tools
        if response.stop_reason == "tool_use":
            # Add Claude's response
            messages.append({"role": "assistant", "content": response.content})
            
            # Execute tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = handle_tool_call(block.name, block.id, block.input)
                    tool_results.append(result)
            
            # Add results back
            messages.append({"role": "user", "content": tool_results})
    
    # 6. Safety valve
    return "Error: Too many iterations"
```

---

# 5. Common Patterns

## Pattern 1: Single Tool Agent
One agent, one tool.

```
User: "What's 2+2?"
Agent: Calls math_tool
Returns: Answer
```

## Pattern 2: Multiple Tool Agent
One agent, multiple tools.

```
User: "Show me weather and book a flight"
Agent: Calls get_weather, then book_flight
Returns: Combined result
```

## Pattern 3: Conditional Tools
Use different tools based on request.

```
User: "Show me weather in NY"
Agent: 
  if "weather" in request:
    call get_weather
  if "book" in request:
    call book_flight
```

## Pattern 4: Chained Tools
Use output of one tool as input to another.

```
User: "Get weather then suggest clothes"
Agent:
  1. get_weather(city)
  2. suggest_clothes(weather_result)
```

---

# 6. Error Handling (The 4 Categories)

Always categorize errors properly!

```python
try:
    result = execute_tool(...)
    return success(result)

except TimeoutError:
    # Network issue - CAN retry
    return error("transient", isRetryable=True)

except PermissionError:
    # Access denied - CANNOT retry
    return error("permission", isRetryable=False)

except ValueError:
    # Bad input - CANNOT retry
    return error("validation", isRetryable=False)

except Exception:
    # Unexpected - CANNOT retry
    return error("internal", isRetryable=False)
```

---

# 7. Debugging Tips

### Issue: Agent loops infinitely
**Solution:** Check MAX_ITERATIONS safety valve

### Issue: Tool not being called
**Solution:** 
1. Check tool description clarity
2. Ensure Claude understands it
3. Test tool directly first

### Issue: Tool returns wrong data
**Solution:**
1. Print input before processing
2. Add validation
3. Return structured JSON

### Issue: Error not caught
**Solution:**
1. Use try-except properly
2. Log errors for debugging
3. Return structured error response

---

# 8. Best Practices

✅ **DO:**
- Write clear tool descriptions
- Validate inputs
- Return structured JSON
- Handle all error cases
- Use type hints
- Add comments

❌ **DON'T:**
- Make tools do too much
- Use vague descriptions
- Skip error handling
- Return plain text
- Ignore MAX_ITERATIONS
- Forget validation

---

# Key Takeaways

1. **Agents are loops** - They keep calling Claude until done
2. **Tools are functions** - Well-defined ways to do work
3. **Messages matter** - Conversation history guides Claude
4. **Errors need categories** - 4-category schema for reliability
5. **Validation is key** - Always check inputs
6. **Descriptions guide behavior** - Clear descriptions = better tool use

---

# Next Steps

1. ✅ Read `math_tutor_agent.py` - Understand the structure
2. ✅ Run the agent - See it in action
3. ✅ Do Exercise 1 - Guided learning
4. ✅ Do Exercise 2 - Fill the gaps
5. ✅ Do Exercise 3 - Build from scratch

---

**You're ready to learn! Start with the exercises.** 🚀

