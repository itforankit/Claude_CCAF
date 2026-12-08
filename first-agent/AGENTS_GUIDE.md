# Multi-Agent Suite Guide

A comprehensive collection of Claude-powered agents for different tasks, all following the **Claude Certified Architect** course conventions.

## 📦 Agents Included

### 1. Document Summarizer (`agent.py`)
Summarizes documents from multiple sources with optional web research.

**Features:**
- Read text files, PDFs, and web URLs
- Create concise summaries with key points
- Real web search using DuckDuckGo (no API key)
- Combine document content with web research

**Usage:**
```bash
python agent.py
```

**Example:**
```python
from agent import run_agent
result = run_agent("Summarize /path/to/document.pdf and search for related info")
```

**Tools:**
- `summarize_document` - Create summaries
- `read_file` - Read text files
- `read_pdf` - Extract PDF content
- `read_url` - Fetch web pages
- `web_search` - DuckDuckGo search

---

### 2. Research Agent (`research_agent.py`)
Conducts comprehensive, multi-source research on topics.

**Features:**
- Search primary academic sources
- Find latest news and trends
- Gather expert opinions and analysis
- Fetch full articles for deep dives
- Synthesize findings into reports

**Usage:**
```bash
python research_agent.py
```

**Example:**
```python
from research_agent import run_research_agent
result = run_research_agent("Impact of AI on job markets")
```

**Tools:**
- `search_primary_sources` - Academic research
- `search_news_trends` - Current news
- `search_expert_opinions` - Expert analysis
- `fetch_full_article` - Detailed content
- `synthesize_findings` - Create reports

---

### 3. Code Analyzer (`code_analyzer.py`)
Analyzes source code for quality, security, and improvements.

**Features:**
- Read code files (Python, JavaScript, Go, Java, etc.)
- Analyze code quality and complexity
- Check for security vulnerabilities
- Generate comprehensive documentation
- Suggest refactoring opportunities

**Usage:**
```bash
python code_analyzer.py
```

**Example:**
```python
from code_analyzer import run_code_analyzer
result = run_code_analyzer("Analyze /path/to/main.py for quality and security")
```

**Supported Languages:**
- Python (.py)
- JavaScript (.js)
- TypeScript (.ts)
- Go (.go)
- Java (.java)
- C++ (.cpp)
- C (.c)
- Rust (.rs)
- Ruby (.rb)
- PHP (.php)

**Tools:**
- `read_code_file` - Load code files
- `analyze_code_quality` - Quality metrics
- `check_security_issues` - Security scan
- `generate_documentation` - Create docs
- `suggest_refactoring` - Improvement suggestions

---

### 4. Data Extractor (`data_extractor.py`)
Extracts and structures data from unstructured documents.

**Features:**
- Extract entities and relationships
- Parse tables and lists
- Validate data quality
- Convert to multiple formats (JSON, CSV, XML, Markdown)
- Remove duplicates and normalize data

**Usage:**
```bash
python data_extractor.py
```

**Example:**
```python
from data_extractor import run_data_extractor
result = run_data_extractor("Extract contacts and convert to CSV format")
```

**Tools:**
- `extract_structured_data` - Parse unstructured text
- `parse_tables` - Extract tables
- `validate_data_quality` - Quality checks
- `convert_to_format` - Format conversion
- `deduplicate_data` - Remove duplicates

---

## 🚀 Setup

### Prerequisites
```bash
pip install anthropic requests beautifulsoup4 duckduckgo-search pypdf
export ANTHROPIC_API_KEY="sk-ant-..."
```

### File Structure
```
first-agent/
├── agent.py                 # Document Summarizer
├── research_agent.py        # Research Agent
├── code_analyzer.py         # Code Analyzer
├── data_extractor.py        # Data Extractor
├── README.md               # Quick reference
├── AGENTS_GUIDE.md         # This file
└── sample_data/            # (optional) Your documents
```

---

## 📋 Workflow Examples

### Example 1: Research a Technology Topic
```python
from research_agent import run_research_agent

topic = "Quantum computing and its applications in cryptography"
report = run_research_agent(topic)
print(report)
```

**What happens:**
1. Searches for peer-reviewed quantum computing papers
2. Finds latest quantum computing news
3. Gathers expert perspectives from industry leaders
4. Fetches full articles from promising sources
5. Synthesizes all findings into a comprehensive report

---

### Example 2: Analyze and Document Code
```python
from code_analyzer import run_code_analyzer

request = "Analyze /path/to/api.py and generate documentation"
analysis = run_code_analyzer(request)
print(analysis)
```

**What happens:**
1. Reads the Python file with line numbers
2. Analyzes code quality, complexity, readability
3. Checks for security vulnerabilities
4. Generates API documentation
5. Suggests refactoring opportunities

---

### Example 3: Extract Data from Report
```python
from data_extractor import run_data_extractor

request = "Extract all contacts and financial data from Q4_report.pdf and convert to JSON"
data = run_data_extractor(request)
print(data)
```

**What happens:**
1. Extracts structured data from document
2. Identifies entities and relationships
3. Validates data quality
4. Converts to JSON format
5. Removes duplicates and normalizes

---

### Example 4: Comprehensive Document Analysis
```python
from agent import run_agent

request = """
1. Read the file research.txt
2. Summarize its content
3. Search for papers about the main topic
4. Create a combined report
"""
result = run_agent(request)
print(result)
```

**What happens:**
1. Reads the local file
2. Creates a summary with key points
3. Performs web search for related information
4. Combines findings into integrated report

---

## 🔧 Architecture

All agents follow these conventions:

### Model Selection
- **Model**: `claude-haiku-4-5` (cost-optimized for learning)
- Reason: Fast inference and low cost per token

### Error Handling
Four-category error schema:
```json
{
  "errorCategory": "transient | permission | validation | internal",
  "isRetryable": true/false,
  "description": "Error message",
  "retryAfterMs": 2000  // only for transient
}
```

### Loop Control
- **Primary exit**: `stop_reason == "end_turn"` (agent completed task)
- **Safety valve**: `MAX_ITERATIONS = 50` (prevents infinite loops)
- **Never exits early**: Loop continues until agent finishes naturally

### Message Flow
When `stop_reason == "tool_use"`:
1. Append assistant message with tool_use blocks
2. Execute all tools
3. Append single user message with all tool_results

---

## 🛠️ Customization

### Adding New Tools

1. Add tool schema to `tools` array:
```python
{
    "name": "my_tool",
    "description": "WHAT it does. WHEN to use. NOT for X. Returns Y.",
    "input_schema": {
        "type": "object",
        "properties": {...},
        "required": [...]
    }
}
```

2. Implement in `execute_tool()`:
```python
elif tool_name == "my_tool":
    param = tool_input.get("param", "")
    if not param:
        raise ValueError("param is required")
    # Implementation
    return json.dumps(result)
```

3. Update error handling in `handle_tool_call()` if needed.

### Integrating Real APIs

Replace mock implementations with real API calls:

**Example: Real web search**
```python
from duckduckgo_search import DDGS

ddgs = DDGS()
results = []
for result in ddgs.text(query, max_results=num_results):
    results.append({
        "title": result.get("title"),
        "snippet": result.get("body"),
        "url": result.get("href")
    })
```

---

## 📊 Output Formats

### Document Summarizer
```json
{
  "summary": "Concise overview...",
  "key_points": ["Point 1", "Point 2"],
  "word_count": 500,
  "line_count": 20,
  "search_results": [...]
}
```

### Research Agent
```json
{
  "topic": "Query",
  "primary_sources": [...],
  "news_trends": [...],
  "expert_opinions": [...],
  "synthesis": {
    "key_patterns": [...],
    "recommendations": [...]
  }
}
```

### Code Analyzer
```json
{
  "language": "Python",
  "quality_analysis": {
    "complexity": "medium",
    "readability": "good",
    "issues": [...]
  },
  "security": {
    "vulnerabilities": [],
    "anti_patterns": [...]
  },
  "documentation": "Generated docs...",
  "refactoring": [...]
}
```

### Data Extractor
```json
{
  "extracted": {
    "entities": [...],
    "relationships": [...],
    "metadata": {}
  },
  "validation": {
    "quality_score": 0.95,
    "issues": []
  },
  "converted": "CSV, JSON, or XML output"
}
```

---

## 📝 Notes

- All agents use **mock data** by default for demonstration
- Real integrations can be added by replacing tool implementations
- Agents respect user input and don't hallucinate about tools
- Error handling ensures all issues are categorized and reportable
- System prompts guide agent behavior without hardcoding responses

---

## 🐛 Troubleshooting

### "Module not found" error
```bash
pip install anthropic requests beautifulsoup4 duckduckgo-search pypdf
```

### "API key not set"
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Agent loops too long
- Check that system prompt doesn't encourage unnecessary tool calls
- Verify tool descriptions are clear to prevent misuse
- Review `MAX_ITERATIONS` limit

### Poor results
- Refine system prompt for the specific task
- Ensure tool descriptions match actual behavior
- Check that user input is specific enough

---

## 📚 Reference

- Course material: `docs/agent-guide.md` in parent directory
- Conventions: `.claude/skills/create-agent/reference.md`
- API docs: https://docs.anthropic.com
- Supported file types by agent:
  - Summarizer: .txt, .md, .py, .json, .pdf, URLs
  - Code Analyzer: .py, .js, .ts, .go, .java, .cpp, .rs, .rb, .php
  - Data Extractor: Any format with structured content
  - Researcher: Any topic

---

## 🤝 Contributing

To add a new agent to this suite:
1. Follow the same directory structure
2. Use `claude-haiku-4-5` model
3. Implement four-category error schema
4. Document tools clearly (WHAT, WHEN, NOT, RETURNS)
5. Include example usage in `if __name__ == "__main__"`

---

## 📄 License

Same as parent project (Claude Certified Architect course materials)
