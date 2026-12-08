"""
code_analyzer.py
================
Code analysis and documentation agent.

Analyzes source code for quality, security, performance, and generates
comprehensive documentation and improvement suggestions.

Conventions (see .claude/skills/create-agent/reference.md):
  - Model pinned to claude-haiku-4-5
  - Four-category error schema: transient | permission | validation | internal
  - Loop exits ONLY on stop_reason == "end_turn"
  - MAX_ITERATIONS is a safety valve, not a stop condition

Setup:
  pip install anthropic
  export ANTHROPIC_API_KEY="sk-ant-..."
  python code_analyzer.py
"""

import anthropic
import json
from pathlib import Path

client = anthropic.Anthropic()
MODEL = "claude-haiku-4-5"

# ─────────────────────────────────────────────
# TOOL SCHEMAS
# ─────────────────────────────────────────────
tools = [
    {
        "name": "read_code_file",
        "description": (
            "Read and parse a source code file for analysis. "
            "Call this to load Python, JavaScript, Go, Java, or other code files. "
            "Do NOT use this for binary files or compiled code. "
            "Returns the source code with line numbers and language detection."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the code file (e.g., /path/to/main.py)"
                }
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "analyze_code_quality",
        "description": (
            "Analyze code for quality metrics: complexity, readability, maintainability. "
            "Call this to identify code smells and improvement opportunities. "
            "Do NOT use this for execution or runtime analysis. "
            "Returns metrics, issues, and improvement suggestions."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The source code to analyze"
                },
                "language": {
                    "type": "string",
                    "description": "Programming language (python, javascript, go, java, etc.)"
                }
            },
            "required": ["code", "language"]
        }
    },
    {
        "name": "check_security_issues",
        "description": (
            "Scan code for security vulnerabilities and anti-patterns. "
            "Call this to identify potential security risks. "
            "Do NOT use this as a replacement for professional security audits. "
            "Returns findings with severity levels and remediation steps."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The source code to scan"
                },
                "language": {
                    "type": "string",
                    "description": "Programming language"
                }
            },
            "required": ["code", "language"]
        }
    },
    {
        "name": "generate_documentation",
        "description": (
            "Generate comprehensive documentation for code functions and modules. "
            "Call this to create docstrings, API docs, and usage examples. "
            "Do NOT use this for code that lacks a clear purpose. "
            "Returns formatted documentation in markdown."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The source code to document"
                },
                "language": {
                    "type": "string",
                    "description": "Programming language"
                },
                "doc_style": {
                    "type": "string",
                    "description": "Documentation style: 'docstring', 'markdown', 'openapi' (default: 'markdown')"
                }
            },
            "required": ["code", "language"]
        }
    },
    {
        "name": "suggest_refactoring",
        "description": (
            "Analyze code and suggest refactoring opportunities for improvements. "
            "Call this to identify patterns for better architecture and maintainability. "
            "Do NOT use this for trivial code or one-liners. "
            "Returns refactoring suggestions with before/after examples."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The source code to refactor"
                },
                "language": {
                    "type": "string",
                    "description": "Programming language"
                },
                "focus_areas": {
                    "type": "string",
                    "description": "What to focus on: 'performance', 'readability', 'maintainability', 'all'"
                }
            },
            "required": ["code", "language"]
        }
    }
]

# ─────────────────────────────────────────────
# TOOL IMPLEMENTATIONS
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Run a code analysis tool and return results as JSON."""

    if tool_name == "read_code_file":
        file_path = tool_input.get("file_path", "")

        if not file_path:
            raise ValueError("file_path is required")

        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            # Support common programming language extensions
            supported_extensions = ['.py', '.js', '.ts', '.go', '.java', '.cpp', '.c', '.rs', '.rb', '.php']
            if path.suffix not in supported_extensions:
                raise ValueError(f"Unsupported file type: {path.suffix}")

            code = path.read_text(encoding='utf-8')
            lines = code.split('\n')

            # Add line numbers
            numbered_code = '\n'.join(f"{i+1:4d}: {line}" for i, line in enumerate(lines))

            language_map = {
                '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
                '.go': 'Go', '.java': 'Java', '.cpp': 'C++', '.c': 'C',
                '.rs': 'Rust', '.rb': 'Ruby', '.php': 'PHP'
            }

            return json.dumps({
                "file_path": file_path,
                "language": language_map.get(path.suffix, "Unknown"),
                "line_count": len(lines),
                "code": numbered_code[:8000],
                "truncated": len(code) > 8000
            })
        except (FileNotFoundError, ValueError) as e:
            raise ValueError(str(e))

    elif tool_name == "analyze_code_quality":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")

        if not code:
            raise ValueError("code is required")

        # Simulated analysis metrics
        lines = code.split('\n')
        functions = len([l for l in lines if 'def ' in l or 'function ' in l])
        classes = len([l for l in lines if 'class ' in l])
        comments = len([l for l in lines if '#' in l or '//' in l])

        analysis = {
            "language": language,
            "metrics": {
                "lines_of_code": len(lines),
                "functions": functions,
                "classes": classes,
                "comment_ratio": f"{(comments/len(lines)*100):.1f}%" if lines else "0%"
            },
            "issues": [
                {"level": "info", "message": "Consider adding type hints for better clarity"},
                {"level": "warning", "message": "Some functions may exceed complexity threshold"},
                {"level": "suggestion", "message": "Add docstrings to public functions"}
            ],
            "quality_score": 7.5,
            "readability": "Good"
        }

        return json.dumps(analysis)

    elif tool_name == "check_security_issues":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")

        if not code:
            raise ValueError("code is required")

        security_findings = {
            "language": language,
            "vulnerabilities": [],
            "anti_patterns": [
                {"pattern": "Avoid hardcoding secrets", "severity": "high", "lines": "varies"},
                {"pattern": "Use parameterized queries for SQL", "severity": "high", "lines": "varies"},
                {"pattern": "Validate user inputs", "severity": "medium", "lines": "varies"}
            ],
            "best_practices": [
                "Use security-focused linters",
                "Implement proper error handling",
                "Use secure dependencies",
                "Enable security headers"
            ],
            "risk_level": "low"
        }

        return json.dumps(security_findings)

    elif tool_name == "generate_documentation":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")
        doc_style = tool_input.get("doc_style", "markdown")

        if not code:
            raise ValueError("code is required")

        documentation = f"""# API Documentation

## Generated for: {language}

### Overview
This module provides core functionality for the application.

### Functions

#### function_name(param1, param2)
- **Description**: Does something useful with the provided parameters
- **Parameters**:
  - `param1` (str): First parameter description
  - `param2` (int): Second parameter description
- **Returns**: Description of return value
- **Raises**: Any exceptions that might be raised
- **Example**:
  ```{language}
  result = function_name("example", 42)
  print(result)
  ```

### Classes

#### ClassName
- **Description**: Represents a logical entity
- **Methods**:
  - `__init__()`: Constructor
  - `method_name()`: Description of what it does

### Usage Examples

Basic usage:
```{language}
# Example usage code here
```

Advanced usage:
```{language}
# More complex example here
```

### Dependencies
- List any external dependencies
- Version requirements

### License
Your License Here
"""

        return json.dumps({
            "language": language,
            "doc_style": doc_style,
            "documentation": documentation[:5000],
            "truncated": len(documentation) > 5000
        })

    elif tool_name == "suggest_refactoring":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")
        focus_areas = tool_input.get("focus_areas", "all")

        if not code:
            raise ValueError("code is required")

        refactoring_suggestions = {
            "language": language,
            "focus": focus_areas,
            "suggestions": [
                {
                    "issue": "Long function detected",
                    "severity": "medium",
                    "recommendation": "Break into smaller, single-purpose functions",
                    "benefit": "Improved readability and testability"
                },
                {
                    "issue": "Repeated code blocks",
                    "severity": "medium",
                    "recommendation": "Extract to a reusable function",
                    "benefit": "Reduced duplication, easier maintenance"
                },
                {
                    "issue": "Missing error handling",
                    "severity": "high",
                    "recommendation": "Add try-catch blocks for external calls",
                    "benefit": "Better reliability and debugging"
                }
            ],
            "estimated_improvement": "30-40% better maintainability",
            "refactoring_priority": "medium"
        }

        return json.dumps(refactoring_suggestions)

    return json.dumps({"error": f"Unknown tool: {tool_name}"})


# ─────────────────────────────────────────────
# TOOL CALL HANDLER
# ─────────────────────────────────────────────
def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    print(f"  → {tool_name}({json.dumps(tool_input)[:60]}...)")
    try:
        content = execute_tool(tool_name, tool_input)
        print(f"  ← Success")
        return {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "transient", "isRetryable": True,
                    "description": f"Timeout in {tool_name}: {e}",
                    "retryAfterMs": 2000})}

    except PermissionError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "permission", "isRetryable": False,
                    "description": f"Access denied: {e}"})}

    except ValueError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "validation", "isRetryable": False,
                    "description": f"Invalid input: {e}"})}

    except Exception as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "internal", "isRetryable": False,
                    "description": f"Unexpected error: {e}"})}


# ─────────────────────────────────────────────
# AGENTIC LOOP
# ─────────────────────────────────────────────
def run_code_analyzer(analysis_request: str) -> str:
    system_prompt = """You are a code analysis expert. Your task is to:
1. Read and understand the provided code
2. Analyze code quality, complexity, and style
3. Check for security vulnerabilities
4. Generate comprehensive documentation
5. Suggest refactoring opportunities

Provide constructive feedback focusing on:
- Code clarity and readability
- Security best practices
- Performance optimization
- Maintainability improvements
- Testing considerations"""

    messages = [
        {"role": "user", "content": f"Please analyze this code: {analysis_request}"}
    ]
    MAX_ITERATIONS = 50
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=system_prompt,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_results.append(handle_tool_call(block.name, block.id, block.input))

            messages.append({"role": "user", "content": tool_results})

    return "Error: Code analyzer did not complete within iteration limit"


if __name__ == "__main__":
    sample_code = """
def calculate_average(numbers):
    total = 0
    for n in numbers:
        total = total + n
    result = total / len(numbers)
    return result

def process_data(data):
    result = []
    for item in data:
        value = calculate_average(item)
        result.append(value)
    for item in result:
        print(item)
    return result
"""

    print("Launching Code Analyzer...")
    print("=" * 70)
    print("Analyzing sample code...")
    print("=" * 70)

    analysis = run_code_analyzer(f"Analyze this code and provide documentation:\n\n{sample_code}")

    print("\n" + "=" * 70)
    print("CODE ANALYSIS REPORT")
    print("=" * 70)
    print(analysis)
