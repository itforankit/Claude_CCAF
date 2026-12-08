# Document Summarizer Agent

A Claude-powered agent that summarizes documents from multiple sources (text files, PDFs, URLs) with real web search using DuckDuckGo.

## Features

- **Multi-Format Support**: Read .txt, .md, PDF files and web URLs
- **Real Web Search**: Integrated DuckDuckGo search (no API key needed)
- **Document Summarization**: Extracts key points and creates concise summaries
- **Flexible Input**: Accept document text, files, or URLs
- **Structured Output**: Returns organized results with key metrics

## Setup

```bash
cd first-agent
pip install anthropic requests beautifulsoup4 duckduckgo-search pypdf
export ANTHROPIC_API_KEY="sk-ant-..."
```

## Usage

### Basic Usage

```bash
python agent.py
```

This runs the included example that summarizes a document about machine learning and searches for related information.

### Custom Documents

Modify the `sample_document` and `user_query` in the `if __name__ == "__main__":` block.

### Integration Examples

```python
from agent import run_agent

# Summarize text
result = run_agent("Summarize this: [your text here]")

# Summarize from file
result = run_agent("Read and summarize the file: /path/to/document.txt")

# Summarize from URL
result = run_agent("Summarize the webpage at https://example.com and search for related info")

# Summarize PDF
result = run_agent("Extract and summarize the PDF: /path/to/file.pdf then search for more context")
```

## Tools Available

### 1. `summarize_document`
- Extracts key points, creates summaries, counts metrics
- **Input**: Document text, optional max length
- **Output**: Summary, key points, word/line counts

### 2. `read_file`
- Reads .txt, .md, .py, .json, .xml files
- **Input**: File path (relative or absolute)
- **Output**: File contents (truncated to 5000 chars)

### 3. `read_pdf`
- Extracts text from PDF files
- **Input**: PDF file path
- **Output**: Extracted text, page count

### 4. `read_url`
- Fetches and parses web pages
- **Input**: Full URL (http:// or https://)
- **Output**: Cleaned text content

### 5. `web_search`
- Real search using DuckDuckGo (no API key)
- **Input**: Search query, optional result count (1-10)
- **Output**: Search results with titles, snippets, URLs

## Architecture

Follows the **Claude Certified Architect** course conventions:

- Model: `claude-haiku-4-5` (cost-optimized)
- Error handling: Four-category schema (transient, permission, validation, internal)
- Loop exit: `stop_reason == "end_turn"` only
- Safety limit: MAX_ITERATIONS=50

## Example Workflows

### Workflow 1: Summarize Local Document
```
User: "Summarize research.txt and find related papers"
Agent: 
  1. Calls read_file → gets content
  2. Calls summarize_document → creates summary
  3. Calls web_search → finds research papers
  4. Returns combined analysis
```

### Workflow 2: Summarize Web Content
```
User: "Summarize the article at https://example.com and search for similar content"
Agent:
  1. Calls read_url → fetches page content
  2. Calls summarize_document → creates summary
  3. Calls web_search → finds related articles
  4. Returns comparative analysis
```

### Workflow 3: Extract and Analyze PDF
```
User: "Extract text from report.pdf, summarize it, and search for industry trends"
Agent:
  1. Calls read_pdf → extracts all text
  2. Calls summarize_document → creates summary
  3. Calls web_search → finds trends
  4. Returns industry analysis
```

## Dependencies

- `anthropic` — Claude API SDK
- `requests` — HTTP requests
- `beautifulsoup4` — HTML parsing
- `duckduckgo-search` — Real web search (free, no API key)
- `pypdf` — PDF text extraction

All install instructions above.
