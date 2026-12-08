# Getting Started - First Agent Enterprise Application

A complete guide to running the enterprise-level multi-agent AI platform.

## 🎯 What You Have

An enterprise-grade Python application with:
- **4 AI Agents**: Summarizer, Researcher, Code Analyzer, Data Extractor
- **FastAPI Backend**: RESTful API with SSE streaming
- **Vanilla JS Frontend**: Real-time web UI with zero build steps
- **Production-Ready**: Proper package structure, error handling, configuration

## ⚡ Quick Start (5 minutes)

### 1. Install Dependencies

```bash
cd first-agent
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy the example
cp .env.example .env

# Edit .env and add your key:
# ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Run the Server

```bash
uvicorn api.main:app --reload --port 8000
```

Output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
🚀 First Agent API started
📚 Available agents:
  - summarizer: Document Summarizer
  - researcher: Research Agent
  - code-analyzer: Code Analyzer
  - data-extractor: Data Extractor
🌐 Open http://localhost:8000 to access the UI
```

### 4. Open Browser

Visit **http://localhost:8000**

## 📖 How to Use

### 1. **Document Summarizer**
   - **Purpose**: Summarize documents, PDFs, URLs
   - **Example**: `"Read and summarize samples/research_paper.txt"`
   - **Tools**: File reading, PDF extraction, web search, summarization

### 2. **Research Agent**
   - **Purpose**: Conduct multi-source research on topics
   - **Example**: `"Research machine learning applications in healthcare"`
   - **Tools**: Academic search, news trends, expert opinions, synthesis

### 3. **Code Analyzer**
   - **Purpose**: Analyze code for quality, security, documentation
   - **Example**: `"Analyze samples/sample_code.py for security issues and generate documentation"`
   - **Tools**: Code quality, security scanning, documentation generation, refactoring suggestions

### 4. **Data Extractor**
   - **Purpose**: Extract structured data from unstructured documents
   - **Example**: `"Extract all contacts and financial data from samples/company_data.txt and convert to JSON"`
   - **Tools**: Data extraction, table parsing, validation, format conversion

## 🏗️ Project Structure

```
first-agent/
├── agents/              # Agent implementations (lean, ~100 lines each)
│   ├── __init__.py     # Agent registry
│   ├── base.py         # Shared agentic loop (runs the agent loop)
│   ├── summarizer.py   # Document summarization
│   ├── researcher.py   # Research agent
│   ├── code_analyzer.py    # Code analysis
│   └── data_extractor.py   # Data extraction
│
├── api/                 # FastAPI application
│   ├── main.py         # App factory, middleware, static mount
│   └── routes/
│       ├── health.py   # GET /health
│       └── agents.py   # POST /api/agents/{type}
│
├── core/               # Shared utilities
│   ├── config.py      # MODEL, MAX_ITERATIONS, env vars
│   └── errors.py      # Four-category error handling
│
├── schemas/           # Pydantic models
│   └── requests.py    # AgentRequest, AgentInfo, etc.
│
├── frontend/          # Vanilla JS + HTML (no build step!)
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── app.js        # Main UI logic
│       └── streaming.js  # SSE client
│
├── samples/           # Test data
│   ├── research_paper.txt
│   ├── sample_code.py
│   └── company_data.txt
│
├── tests/
│   └── test_agents.py
│
├── requirements.txt
├── .env.example
├── README_ENTERPRISE.md
└── GETTING_STARTED.md   # This file
```

## 🔄 How It Works

```
Browser                        Server                    Claude API
  │                               │                         │
  ├─── POST /api/agents/type ──→  │                         │
  │                               ├─ Agent.run() ────────→  │
  │                               │   (streaming events)     │
  │                               │                     tool_use
  │                               ├─────────────────────────→  │
  │                               │                      result │
  │   SSE Stream ←────────────────┤                         │
  │   tool_start                  │                         │
  │   tool_result                 │                         │
  │   text                        │                         │
  │   done                        │                         │
  │                               │                         │
```

## 🧪 Testing

### Run Unit Tests

```bash
python -m pytest tests/test_agents.py -v
# or
python tests/test_agents.py
```

### Manual API Test

```bash
# Health check
curl http://localhost:8000/health
# → {"status": "ok", "service": "first-agent-api"}

# List agents
curl http://localhost:8000/api/agents
# → {"agents": [...]}

# Run agent (SSE)
curl -X POST http://localhost:8000/api/agents/summarizer \
  -H "Content-Type: application/json" \
  -d '{"message":"summarize samples/research_paper.txt"}'
```

## 📂 Key Files to Know

| File | Purpose |
|------|---------|
| `agents/base.py` | The agentic loop that all agents use |
| `agents/summarizer.py` | Document summarizer (refactored from `agent.py`) |
| `core/errors.py` | Error handling (extracted from all 4 original agents) |
| `api/routes/agents.py` | The endpoint that streams agent execution as SSE |
| `frontend/js/streaming.js` | SSE client using fetch + ReadableStream |
| `frontend/js/app.js` | Main UI logic, event handlers, rendering |

## 🔑 Important Concepts

### SSE Streaming

The API uses **Server-Sent Events** to stream agent execution in real time:

```javascript
// Frontend receives events like:
{
  "type": "tool_start",
  "name": "web_search",
  "input": "machine learning healthcare"
}

{
  "type": "tool_result",
  "name": "web_search",
  "result": "{...}"
}

{
  "type": "text",
  "content": "Based on my research..."
}

{
  "type": "done",
  "result": "Complete research report..."
}
```

### Error Handling (Four Categories)

All agents use the same error schema:

```python
"errorCategory": "transient" | "permission" | "validation" | "internal"
"isRetryable": true/false
"description": "Human readable error message"
```

### Course Conventions

✅ **Model**: `claude-haiku-4-5` (cost-optimized)  
✅ **Loop Exit**: `stop_reason == "end_turn"` only  
✅ **Errors**: Four-category schema everywhere  
✅ **Safety**: `MAX_ITERATIONS = 50` prevents infinite loops  

## 🚀 Deployment Options

### Local Development

```bash
uvicorn api.main:app --reload --port 8000
```

### Production

```bash
# Use gunicorn with uvicorn workers
gunicorn api.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Docker

```bash
docker build -t first-agent .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY=sk-ant-... first-agent
```

## 🛠️ Customization

### Add a New Agent

1. Create `agents/my_agent.py`
2. Define `tools`, `execute_tool()`, `run()`
3. Register in `agents/__init__.py`
4. That's it! API and UI auto-discover it

### Customize the Frontend

- **Layout**: Edit `frontend/index.html`
- **Styling**: Edit `frontend/css/styles.css`
- **Logic**: Edit `frontend/js/app.js`
- No build step! Refresh the browser to see changes

### Configure the API

- **Port**: Set `API_PORT` in `.env`
- **Debug**: Set `DEBUG=true` in `.env`
- **Timeout**: Edit `api/routes/agents.py` line `asyncio.wait_for(..., timeout=120)`

## 🐛 Troubleshooting

### ImportError: No module named 'anthropic'

```bash
pip install -r requirements.txt
```

### ANTHROPIC_API_KEY not set

```bash
# Make sure .env exists and has the key
cat .env  # Should show ANTHROPIC_API_KEY=sk-ant-...
```

### Browser shows blank page

1. Check server is running: `curl http://localhost:8000/health`
2. Check browser console for errors (F12)
3. Try `http://localhost:8000/index.html` explicitly

### Agent takes too long / timeouts

- Default timeout is 120 seconds (edit `api/routes/agents.py`)
- Some agents legitimately take time (web searches, etc.)
- Check `uvicorn` logs for errors

## 📚 Learning Resources

- **Plan file**: `/Users/ankitsinghal/.claude/plans/snoopy-moseying-bachman.md`
- **Course guide**: `../docs/agent-guide.md`
- **Full docs**: `README_ENTERPRISE.md`

## ✅ Next Steps

1. ✅ Run the server
2. ✅ Test each agent via the web UI
3. ✅ Read `README_ENTERPRISE.md` for deeper understanding
4. ✅ Customize agents or add your own
5. ✅ Deploy to production

---

**Happy building!** 🚀
