# First Agent - Complete Code Explanation & Deployment Guide

**Table of Contents**
- [1. Architecture Overview](#1-architecture-overview)
- [2. Agent Code Explanation](#2-agent-code-explanation)
- [3. Backend Code Walkthrough](#3-backend-code-walkthrough)
- [4. Frontend Code Walkthrough](#4-frontend-code-walkthrough)
- [5. Deployment to Free Providers](#5-deployment-to-free-providers)

---

# 1. Architecture Overview

## 1.1 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     USER BROWSER                             │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Frontend (Vanilla JS)                                 │  │
│  │  - index.html: UI Layout                              │  │
│  │  - app.js: Event handling, state management           │  │
│  │  - streaming.js: SSE event handling                   │  │
│  │  - styles.css: Responsive dark theme                 │  │
│  └────────────────────────────────────────────────────────┘  │
│                         ▲                                      │
│                         │ HTTP/SSE                            │
│                         ▼                                      │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                   FASTAPI SERVER                             │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  api/main.py                                           │  │
│  │  - App factory, CORS, static files                    │  │
│  └────────────────────────────────────────────────────────┘  │
│          ▲                                   ▼               │
│          │                                   │               │
│  ┌───────┴──────────┐          ┌────────────┴────────────┐  │
│  │ api/routes/      │          │ Agent Execution         │  │
│  │  - health.py     │          │                         │  │
│  │  - agents.py     │          └────────────┬────────────┘  │
│  │    (SSE stream)  │                       ▼               │
│  └──────────────────┘          ┌────────────────────────┐   │
│                                │ agents/base.py         │   │
│                                │ - Agentic loop        │   │
│                                │ - Tool execution      │   │
│                                │ - Callbacks           │   │
│                                └────────────┬──────────┘    │
│                                             ▼               │
│                 ┌───────────────────────────────────────┐  │
│                 │ agents/{type}.py                      │  │
│                 │ - summarizer.py (5 tools)           │  │
│                 │ - researcher.py (5 tools)           │  │
│                 │ - code_analyzer.py (5 tools)        │  │
│                 │ - data_extractor.py (5 tools)       │  │
│                 └───────────────────────────────────────┘  │
│                                             ▲               │
│                 ┌───────────────────────────┴────────────┐  │
│                 │ Shared Utilities                       │  │
│                 │ - core/errors.py (error handling)    │  │
│                 │ - core/config.py (config)            │  │
│                 │ - schemas/requests.py (models)       │  │
│                 └──────────────────────────────────────┘   │
│                                             ▲               │
│                                             │               │
│                                      Claude API             │
│                                             │               │
└─────────────────────────────────────────────────────────────┘
```

## 1.2 Data Flow

```
1. User enters message in browser
   ↓
2. Frontend sends: POST /api/agents/{type} {message: "..."}
   ↓
3. api/routes/agents.py receives request
   ├─ Creates async queue for events
   ├─ Starts agent in background thread
   └─ Returns StreamingResponse (SSE)
   ↓
4. agents/{type}.run(message, on_event) called
   ├─ Calls agents/base.run_agent_loop()
   └─ Passes on_event callback
   ↓
5. run_agent_loop() executes:
   Loop (until stop_reason == "end_turn"):
     ├─ Call Claude API
     ├─ If tool_use:
     │  ├─ on_event("tool_start")
     │  ├─ Call handle_tool_call() [from core/errors.py]
     │  ├─ Execute tool (e.g., web_search)
     │  └─ on_event("tool_result")
     └─ If end_turn:
        ├─ on_event("text", final_response)
        └─ on_event("done")
   ↓
6. on_event fires → queue.put_nowait(event)
   ↓
7. API streams: data: {event_json}\n\n
   ↓
8. Frontend receives SSE event
   ├─ Parse JSON
   ├─ Update UI (tool log, results)
   └─ Render markdown if final
   ↓
9. User sees live progress!
```

## 1.3 Layered Architecture

```
┌──────────────────────────────────────┐
│   PRESENTATION LAYER                 │
│   frontend/ (UI)                     │
│   - HTML layout                      │
│   - CSS styling                      │
│   - JS event handling                │
└──────────────────────────────────────┘
            ▼ HTTP/SSE
┌──────────────────────────────────────┐
│   API LAYER                          │
│   api/ (FastAPI routes)              │
│   - /health                          │
│   - /api/agents (list)               │
│   - /api/agents/{type} (SSE)         │
└──────────────────────────────────────┘
            ▼ Python functions
┌──────────────────────────────────────┐
│   BUSINESS LOGIC LAYER               │
│   agents/ (Agent implementations)    │
│   - Agentic loop                     │
│   - Tool definitions                 │
│   - Execute tool functions           │
└──────────────────────────────────────┘
            ▼ Shared utilities
┌──────────────────────────────────────┐
│   DATA & UTILITY LAYER               │
│   core/ + schemas/                   │
│   - Config management                │
│   - Error handling                   │
│   - Pydantic models                  │
└──────────────────────────────────────┘
```

---

# 2. Agent Code Explanation

## 2.1 Agent Structure (All 4 Follow Same Pattern)

Every agent has this structure:

```python
# 1. SYSTEM PROMPT
SYSTEM_PROMPT = "You are a [specialist]. Your task is to..."

# 2. TOOLS ARRAY
tools = [
    {
        "name": "tool_name",
        "description": "What it does. When to use. Not for X. Returns Y.",
        "input_schema": {
            "type": "object",
            "properties": {...},
            "required": [...]
        }
    }
]

# 3. EXECUTE_TOOL FUNCTION
def execute_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "my_tool":
        # Implement logic
        return json.dumps(result)
    raise ValueError(f"Unknown tool: {tool_name}")

# 4. RUN FUNCTION (Entry point)
def run(message: str, on_event=None) -> str:
    return run_agent_loop(message, tools, execute_tool, SYSTEM_PROMPT, on_event)
```

## 2.2 Document Summarizer (agents/summarizer.py)

**Purpose:** Summarizes documents from multiple sources

**Code Walkthrough:**

```python
# Step 1: Tools Defined
tools = [
    "summarize_document",    # Summarize text
    "read_file",            # Read .txt, .md files
    "read_pdf",             # Extract PDF text
    "read_url",             # Fetch web pages
    "web_search"            # Search the web
]

# Step 2: Input Schema Example
{
    "name": "read_file",
    "input_schema": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"}  # e.g., "samples/paper.txt"
        },
        "required": ["file_path"]
    }
}

# Step 3: execute_tool Implementation
def execute_tool(tool_name, tool_input):
    if tool_name == "read_file":
        # 1. Get file path from input
        file_path = tool_input.get("file_path")
        
        # 2. Validate
        if not file_path:
            raise ValueError("file_path is required")
        
        # 3. Read file
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # 4. Return as JSON
        content = path.read_text()
        return json.dumps({
            "file_path": file_path,
            "content": content[:5000],  # Limit to 5000 chars
            "size_bytes": len(content)
        })
```

**Flow:**
```
User: "Read and summarize samples/research_paper.txt"
  ↓
Agent: Calls read_file({"file_path": "samples/research_paper.txt"})
  ↓
execute_tool: Returns file content
  ↓
Agent: Calls summarize_document({"document_text": "...", "max_length": 150})
  ↓
execute_tool: Returns summary with key_points
  ↓
(Optional) Agent: Calls web_search({"query": "research paper topic"})
  ↓
execute_tool: Returns search results
  ↓
Agent: Synthesizes and returns combined result
```

## 2.3 Research Agent (agents/researcher.py)

**Purpose:** Conducts multi-source research

**Tools:**
```python
"search_primary_sources"    # Academic papers
"search_news_trends"        # Latest news
"search_expert_opinions"    # Expert analysis
"fetch_full_article"        # Get full content from URL
"synthesize_findings"       # Combine all research
```

**Flow:**
```
User: "Research AI in healthcare"
  ↓
Agent:
  1. search_primary_sources("AI healthcare research papers")
     → Returns academic papers and links
  
  2. search_news_trends("AI healthcare 2024 2025")
     → Returns latest news articles
  
  3. search_expert_opinions("AI healthcare expert opinions")
     → Returns expert perspectives
  
  4. fetch_full_article(url) for promising sources
     → Gets full text of important articles
  
  5. synthesize_findings(all_research_compiled)
     → Combines all findings into report
  ↓
Returns: Comprehensive research report
```

## 2.4 Code Analyzer (agents/code_analyzer.py)

**Purpose:** Analyzes code for quality and security

**Tools:**
```python
"read_code_file"            # Load code (Python, JS, Go, Java, etc.)
"analyze_code_quality"      # Check complexity, readability
"check_security_issues"     # Find vulnerabilities
"generate_documentation"    # Create API docs
"suggest_refactoring"       # Improvement suggestions
```

**Example:**
```
User: "Analyze samples/sample_code.py for security"
  ↓
Agent:
  1. read_code_file("samples/sample_code.py")
     → Returns code with line numbers
  
  2. check_security_issues(code, "python")
     → Finds: hardcoded API key, weak email validation
     → Returns: vulnerability list with severity
  
  3. analyze_code_quality(code, "python")
     → Metrics: 90 LOC, 5 functions, 0 classes
     → Quality score: 7.5/10
     → Issues: low comment ratio
  
  4. generate_documentation(code, "python")
     → Returns: markdown API docs
  
  5. suggest_refactoring(code, "python", "all")
     → Returns: refactoring opportunities
  ↓
Returns: Complete code analysis report
```

## 2.5 Data Extractor (agents/data_extractor.py)

**Purpose:** Extracts structured data from unstructured text

**Tools:**
```python
"extract_structured_data"   # Parse entities and relationships
"parse_tables"              # Extract table data
"validate_data_quality"     # Check completeness and consistency
"convert_to_format"         # CSV, JSON, XML, Markdown
"deduplicate_data"          # Remove duplicates, normalize
```

**Example:**
```
User: "Extract contacts from samples/company_data.txt, convert to JSON"
  ↓
Agent:
  1. extract_structured_data(text, "contacts")
     → Finds: names, emails, phones, departments
     → Returns: JSON with entities
  
  2. parse_tables(text)
     → If tables present: returns structured rows/cols
  
  3. validate_data_quality(extracted_data, "all")
     → Checks: completeness (100%), format (valid), consistency
     → Quality score: 0.95/1.0
  
  4. deduplicate_data(data, "exact")
     → Original: 100 records
     → Duplicates found: 15
     → Final: 85 records
  
  5. convert_to_format(data, "json")
     → Returns: data as JSON
  ↓
Returns: Cleaned, deduplicated JSON data
```

---

# 3. Backend Code Walkthrough

## 3.1 Shared Agentic Loop (agents/base.py)

**This is the CORE - all agents use this!**

```python
def run_agent_loop(
    user_message,       # What user asks
    tools,              # List of tool schemas
    execute_tool_fn,    # Function to execute tools
    system_prompt,      # Agent instructions
    on_event           # Callback for streaming
) -> str:
    """
    The main agent loop. Runs until stop_reason == "end_turn"
    """
    messages = [{"role": "user", "content": user_message}]
    iteration = 0

    while iteration < MAX_ITERATIONS:  # Safety valve = 50
        iteration += 1

        # 1. CALL CLAUDE API
        response = client.messages.create(
            model=MODEL,              # "claude-haiku-4-5"
            max_tokens=4096,
            system=system_prompt,
            tools=tools,              # Our tool definitions
            messages=messages,
        )

        # 2. CHECK RESPONSE TYPE
        if response.stop_reason == "end_turn":
            # ✅ DONE! Return final text
            for block in response.content:
                if block.type == "text":
                    if on_event:
                        on_event({"type": "done", "result": block.text})
                    return block.text
            return ""

        elif response.stop_reason == "tool_use":
            # 🔧 CLAUDE WANTS TO USE A TOOL

            # Step 1: Add assistant message (her tool calls)
            messages.append({"role": "assistant", "content": response.content})

            # Step 2: Execute all tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    # Call our tool handler
                    result = handle_tool_call(
                        block.name,         # e.g., "web_search"
                        block.id,           # Unique ID for this call
                        block.input,        # e.g., {"query": "AI trends"}
                        execute_tool_fn,    # Function to execute
                        on_event            # For streaming
                    )
                    tool_results.append(result)

            # Step 3: Add results back to Claude
            messages.append({"role": "user", "content": tool_results})
            # Loop continues, Claude gets results and responds

    # If we get here: too many iterations
    return "Error: Max iterations reached"
```

**Key Concepts:**
1. **Message Flow**: User → Assistant → Tool Results → Loop back
2. **Exit Condition**: Only `stop_reason == "end_turn"` causes return
3. **Streaming**: on_event callbacks fire for real-time updates
4. **Safety**: MAX_ITERATIONS = 50 prevents infinite loops

## 3.2 Error Handling (core/errors.py)

**Extracted from duplication - all agents use this**

```python
def handle_tool_call(
    tool_name,          # "web_search"
    tool_id,            # Unique ID from Claude
    tool_input,         # {"query": "..."}
    execute_tool_fn,    # Function to run
    on_event            # Callback
) -> dict:
    """
    Safely execute tool and return structured result.
    Four-category error handling:
    - transient: Retry (TimeoutError)
    - permission: Can't retry (PermissionError)
    - validation: Input problem (ValueError)
    - internal: Unexpected (Exception)
    """

    # 1. STREAMING: Tool starting
    if on_event:
        on_event({"type": "tool_start", "name": tool_name})

    try:
        # 2. EXECUTE TOOL
        content = execute_tool_fn(tool_name, tool_input)
        result = {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        # Network timeout - can retry
        result = {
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
        # Access denied - can't retry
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
        # Bad input - can't retry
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
        # Unexpected error
        result = {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "is_error": True,
            "content": json.dumps({
                "errorCategory": "internal",
                "isRetryable": False,
                "description": f"Internal error: {e}"
            })
        }

    # 3. STREAMING: Tool completed
    if on_event:
        on_event({"type": "tool_result", "name": tool_name})

    return result
```

## 3.3 FastAPI Routes (api/routes/agents.py)

**How the API works**

```python
@router.post("/{agent_type}")
async def run_agent(agent_type: str, body: AgentRequest):
    """
    POST /api/agents/summarizer
    {
        "message": "summarize samples/research_paper.txt"
    }
    
    Returns: SSE Stream
    """

    # 1. VALIDATE AGENT TYPE
    if agent_type not in AGENTS:
        raise HTTPException(status_code=404, detail="Agent not found")

    agent_module = AGENTS[agent_type]  # Get the agent

    # 2. CREATE STREAMING RESPONSE
    async def stream():
        """Generate SSE events"""
        queue = asyncio.Queue()
        loop = asyncio.get_running_loop()

        def on_event(event):
            """Callback: add event to queue"""
            loop.call_soon_threadsafe(queue.put_nowait, event)

        # 3. START AGENT IN BACKGROUND THREAD
        # (We use threading because agent calls might be slow)
        def run_in_thread():
            try:
                # Call agent with on_event callback
                agent_module.run(body.message, on_event=on_event)
                # Signal completion
                loop.call_soon_threadsafe(
                    queue.put_nowait,
                    {"type": "done", "result": "Agent completed"}
                )
            except Exception as e:
                loop.call_soon_threadsafe(
                    queue.put_nowait,
                    {"type": "error", "message": str(e)}
                )

        thread = threading.Thread(target=run_in_thread, daemon=True)
        thread.start()

        # 4. STREAM EVENTS
        try:
            while True:
                try:
                    # Wait for event (120s timeout)
                    event = await asyncio.wait_for(queue.get(), timeout=120)
                except asyncio.TimeoutError:
                    yield f"data: {json.dumps({'type': 'error'})}\n\n"
                    break

                # Send as SSE
                yield f"data: {json.dumps(event)}\n\n"

                # Stop if done or error
                if event.get("type") in ("done", "error"):
                    break
        except GeneratorExit:
            pass

    # 5. RETURN STREAMING RESPONSE
    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )
```

**SSE Event Format:**
```
SSE Event Stream:
data: {"type": "tool_start", "name": "web_search", "input": "AI healthcare"}
data: {"type": "tool_result", "name": "web_search", "result": "Found 5 results..."}
data: {"type": "text", "content": "Based on my research..."}
data: {"type": "done", "result": "Complete report"}
```

---

# 4. Frontend Code Walkthrough

## 4.1 Main UI Logic (frontend/js/app.js)

```javascript
// STATE
let selectedAgent = null;

// 1. LOAD AGENTS FROM API
async function loadAgents() {
    const response = await fetch('/api/agents');
    const data = await response.json();
    
    // Create agent cards
    data.agents.forEach(agent => {
        const card = `
            <div class="agent-card" data-type="${agent.type}">
                <strong>${agent.name}</strong>
                <p>${agent.description}</p>
            </div>
        `;
        // Add to page
    });
}

// 2. HANDLE USER CLICKING "RUN"
async function handleRun() {
    const message = userInput.value;
    
    // Start streaming
    await streamAgent(selectedAgent, message, {
        onToolStart: (tool) => {
            // Add to tool log
            addLogItem('tool_start', `🔄 ${tool.name}`, tool.input);
        },
        
        onToolResult: (result) => {
            // Update tool log
            addLogItem('tool_result', `✅ ${result.name}`, result.result);
        },
        
        onText: (content) => {
            // Show partial result
            resultPanel.innerHTML = marked.parse(content);
        },
        
        onDone: (result) => {
            // Show final result
            resultPanel.innerHTML = marked.parse(result);
            runBtn.disabled = false;
        },
        
        onError: (message) => {
            // Show error
            resultPanel.innerHTML = `<p style="color: red;">Error: ${message}</p>`;
        }
    });
}

// 3. RENDER RESULTS
function addLogItem(type, title, content) {
    const item = document.createElement('div');
    item.className = `log-item ${type}`;
    item.innerHTML = `
        <span>${type === 'tool_start' ? '🔄' : '✅'}</span>
        <div>
            <strong>${title}</strong>
            <p>${content}</p>
        </div>
    `;
    toolLog.appendChild(item);
}
```

## 4.2 SSE Streaming Client (frontend/js/streaming.js)

```javascript
export async function streamAgent(agentType, message, callbacks) {
    /*
    Uses fetch() with ReadableStream to consume SSE POST response
    (EventSource only supports GET)
    */
    
    try {
        // 1. SEND REQUEST
        const response = await fetch(`/api/agents/${agentType}`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message})
        });

        if (!response.ok) {
            callbacks.onError?.(await response.text());
            return;
        }

        // 2. READ STREAM
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const {done, value} = await reader.read();
            if (done) break;

            // 3. PARSE SSE EVENTS
            buffer += decoder.decode(value, {stream: true});
            const lines = buffer.split('\n');
            buffer = lines.pop() || '';

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    try {
                        const event = JSON.parse(data);
                        
                        // 4. DISPATCH TO CALLBACKS
                        if (event.type === 'tool_start') {
                            callbacks.onToolStart?.(event);
                        } else if (event.type === 'tool_result') {
                            callbacks.onToolResult?.(event);
                        } else if (event.type === 'text') {
                            callbacks.onText?.(event.content);
                        } else if (event.type === 'done') {
                            callbacks.onDone?.(event.result);
                        } else if (event.type === 'error') {
                            callbacks.onError?.(event.message);
                        }
                    } catch (e) {
                        console.error('Parse error:', e);
                    }
                }
            }
        }

        callbacks.onDone?.();
    } catch (error) {
        callbacks.onError?.(error.message);
    }
}
```

---

# 5. Deployment to Free Providers

## 5.1 Option 1: Render.com (Recommended - Easy)

**Why Render?**
- Free tier: 750 hrs/month (free dyno)
- Native Python support
- Auto deploys from GitHub
- Easy environment variables

**Step-by-Step:**

### Step 1: Prepare Your Code

```bash
# 1. Create GitHub repository
git init
git add .
git commit -m "Initial commit"
# Push to GitHub (create repo first)
git remote add origin https://github.com/YOUR_USERNAME/first-agent.git
git push -u origin main
```

### Step 2: Create Render Service

1. Go to https://render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub account
4. Select your repository
5. Configure:

```
Name: first-agent
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Step 3: Set Environment Variables

In Render dashboard:
1. Go to "Environment"
2. Add: `ANTHROPIC_API_KEY=sk-ant-...`

### Step 4: Deploy

```
Click "Create Web Service"
→ Render builds and deploys
→ You get a URL: https://first-agent-xxxx.onrender.com
```

**Access Your App:**
```
https://first-agent-xxxx.onrender.com
```

**Note:** Free tier apps go to sleep after 15 min inactivity

---

## 5.2 Option 2: Replit (Very Easy)

**Why Replit?**
- Zero setup
- Code editor included
- Easy to share
- Free tier is generous

**Step-by-Step:**

### Step 1: Create Replit Project

1. Go to https://replit.com
2. Click "+ Create"
3. Click "Import from GitHub"
4. Paste your GitHub URL
5. Create

### Step 2: Set Secrets

In Replit:
1. Left sidebar: "Secrets" (lock icon)
2. Add: `ANTHROPIC_API_KEY=sk-ant-...`

### Step 3: Run

```bash
# In Replit terminal
cd first-agent
pip install -r requirements.txt
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

**Access Your App:**
```
Replit generates a URL automatically
https://FirstAgent.replit.dev
```

---

## 5.3 Option 3: Fly.io (Most Powerful Free)

**Why Fly.io?**
- 3 shared-cpu VMs free
- Good performance
- Global deployment
- Persistent storage option

**Step-by-Step:**

### Step 1: Install Flyctl

```bash
# macOS
brew install flyctl

# Windows/Linux
# See https://fly.io/docs/hands-on/install/
```

### Step 2: Create Dockerfile

Create `Dockerfile` in `first-agent/`:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

### Step 3: Deploy

```bash
cd first-agent

# Login
flyctl auth login

# Create app
flyctl launch

# When prompted:
# - App name: first-agent
# - Region: Choose closest
# - Configure: No PostgreSQL needed

# Set secrets
flyctl secrets set ANTHROPIC_API_KEY=sk-ant-...

# Deploy
flyctl deploy
```

**Access Your App:**
```
flyctl open
```

---

## 5.4 Option 4: Railway (Simple)

**Why Railway?**
- GitHub integration
- $5 free credit/month (usually enough)
- Simple UI
- 500GB bandwidth

**Step-by-Step:**

### Step 1: Connect GitHub

1. Go to https://railway.app
2. Click "New Project"
3. Click "Deploy from GitHub repo"
4. Connect and select your repo

### Step 2: Configure

Railway auto-detects Python:
1. Set environment variable: `ANTHROPIC_API_KEY=sk-ant-...`
2. Set start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

### Step 3: Deploy

```
Click "Deploy"
→ Railway builds and deploys
→ You get a URL in the dashboard
```

**Access Your App:**
```
Click the generated URL in Railway dashboard
```

---

## 5.5 Option 5: Heroku (Paid - $7/month minimum)

**Note:** Heroku's free tier ended, but cheapest paid option

```bash
# If using Heroku
brew install heroku/brew/heroku

heroku login

cd first-agent

heroku create your-app-name

heroku config:set ANTHROPIC_API_KEY=sk-ant-...

# Create Procfile
echo "web: uvicorn api.main:app --host 0.0.0.0 --port \$PORT" > Procfile

git push heroku main

heroku open
```

---

## 5.6 Comparison Table

| Provider | Cost | Setup | Performance | Best For |
|----------|------|-------|-------------|----------|
| **Render** | Free (750 hrs) | Easy | Good | Learning |
| **Replit** | Free | Very Easy | Good | Beginners |
| **Fly.io** | Free (3 VMs) | Medium | Excellent | Production |
| **Railway** | $5/month free | Easy | Good | Hobby |
| **Heroku** | $7/month | Easy | Good | Production |

---

## 5.7 Troubleshooting Deployment

### Problem: "Module not found"

**Solution:**
```bash
# Make sure requirements.txt is up to date
pip install -r requirements.txt

# Redeploy
# (Different for each provider - check their docs)
```

### Problem: "ANTHROPIC_API_KEY not set"

**Solution:**
```
Check environment variables in provider dashboard
Make sure it's exactly: ANTHROPIC_API_KEY=sk-ant-...
Not: api_key= or anthropic_key=
```

### Problem: "Port already in use"

**Solution:**
```bash
# Use $PORT environment variable (most providers set it)
uvicorn api.main:app --host 0.0.0.0 --port $PORT

# Or hardcode:
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Problem: "Timeout errors"

**Solution:**
1. Check agent is working locally first
2. Increase timeout in `api/routes/agents.py`:
   ```python
   asyncio.wait_for(queue.get(), timeout=300)  # 5 minutes
   ```
3. Some agents (research) take time - this is normal

### Problem: "Frontend loads but buttons don't work"

**Solution:**
```
1. Open browser DevTools (F12)
2. Check Console for errors
3. Check Network tab - POST requests should return 200
4. Make sure API URL is correct (should be same domain)
```

---

## 5.8 Production Checklist

Before deploying to production:

```
☐ API key is in environment variables (NOT in code)
☐ requirements.txt has all dependencies
☐ .env.example exists (but not .env)
☐ Dockerfile or Procfile configured
☐ Health check works: GET /health → {"status": "ok"}
☐ Agent works: POST /api/agents/summarizer
☐ Frontend loads: GET / → index.html
☐ CORS headers set (FastAPI middleware added)
☐ Timeout set appropriately (120-300 seconds)
☐ Error handling in place
☐ Logging configured (optional but recommended)
```

---

## 5.9 Monitoring Your Deployment

**Check if running:**
```bash
curl https://your-app-url/health
# Should return: {"status": "ok", "service": "first-agent-api"}
```

**Check logs:**

**Render:**
```
Dashboard → Your Service → Logs
```

**Replit:**
```
Replit Console shows logs automatically
```

**Fly.io:**
```bash
flyctl logs
```

**Railway:**
```
Dashboard → Logs tab
```

---

## 5.10 Advanced: Custom Domain

If you have a domain:

**Render:**
```
Settings → Custom Domains → Add Domain
```

**Fly.io:**
```bash
flyctl certs add your-domain.com
# Follow DNS setup instructions
```

**Railway/Replit:**
```
Dashboard → Settings → Custom Domain
```

---

# Summary Table: Code Components

| Component | File | Purpose | Key Function |
|-----------|------|---------|--------------|
| **Frontend** | index.html | UI Layout | Display agents & results |
| | app.js | Event Handling | User interactions |
| | streaming.js | SSE Client | Receive real-time events |
| | styles.css | Styling | Dark theme UI |
| **API** | main.py | FastAPI App | Setup, routes, middleware |
| | routes/agents.py | Streaming Endpoint | SSE /api/agents/{type} |
| | routes/health.py | Health Check | GET /health |
| **Agents** | base.py | Agentic Loop | Core: Claude calls |
| | summarizer.py | 5 Tools | File/PDF/URL/Search/Summarize |
| | researcher.py | 5 Tools | Research multi-source |
| | code_analyzer.py | 5 Tools | Code quality/security |
| | data_extractor.py | 5 Tools | Extract/parse/validate data |
| **Core** | config.py | Configuration | MODEL, MAX_ITERATIONS |
| | errors.py | Error Handler | 4-category error schema |
| **Schema** | requests.py | Pydantic Models | AgentRequest, etc. |

---

**You now have:**
- ✅ Complete architecture understanding
- ✅ Code explanation for all 4 agents
- ✅ Backend walkthrough
- ✅ Frontend walkthrough
- ✅ 5 free deployment options
- ✅ Troubleshooting guide
- ✅ Production checklist

**Next Steps:**
1. Choose a deployment provider (Render or Replit recommended)
2. Follow the step-by-step guide
3. Push your code
4. Access your app via the provided URL!

---

*Happy deploying! 🚀*
