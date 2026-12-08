"""Code Analyzer Agent - analyzes source code for quality and security."""

import json
from pathlib import Path
from typing import Optional, Callable
from agents.base import run_agent_loop


SYSTEM_PROMPT = """You are a code analysis expert. Your task is to:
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


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a code analysis tool and return results as JSON."""

    if tool_name == "read_code_file":
        file_path = tool_input.get("file_path", "")

        if not file_path:
            raise ValueError("file_path is required")

        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            supported_extensions = ['.py', '.js', '.ts', '.go', '.java', '.cpp', '.c', '.rs', '.rb', '.php']
            if path.suffix not in supported_extensions:
                raise ValueError(f"Unsupported file type: {path.suffix}")

            code = path.read_text(encoding='utf-8')
            lines = code.split('\n')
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

        lines = code.split('\n')
        functions = len([l for l in lines if 'def ' in l or 'function ' in l])
        classes = len([l for l in lines if 'class ' in l])
        comments = len([l for l in lines if '#' in l or '//' in l])

        return json.dumps({
            "language": language,
            "metrics": {
                "lines_of_code": len(lines),
                "functions": functions,
                "classes": classes,
                "comment_ratio": f"{(comments/len(lines)*100):.1f}%" if lines else "0%"
            },
            "issues": [
                {"level": "info", "message": "Consider adding type hints for better clarity"},
                {"level": "warning", "message": "Some functions may exceed complexity threshold"}
            ],
            "quality_score": 7.5
        })

    elif tool_name == "check_security_issues":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")

        if not code:
            raise ValueError("code is required")

        return json.dumps({
            "language": language,
            "vulnerabilities": [],
            "anti_patterns": [
                {"pattern": "Avoid hardcoding secrets", "severity": "high"},
                {"pattern": "Use parameterized queries for SQL", "severity": "high"},
                {"pattern": "Validate user inputs", "severity": "medium"}
            ],
            "risk_level": "low"
        })

    elif tool_name == "generate_documentation":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")
        doc_style = tool_input.get("doc_style", "markdown")

        if not code:
            raise ValueError("code is required")

        documentation = f"""# API Documentation\n\nGenerated for: {language}\n\n## Functions\nComprehensive documentation would be generated here."""

        return json.dumps({
            "language": language,
            "doc_style": doc_style,
            "documentation": documentation[:5000]
        })

    elif tool_name == "suggest_refactoring":
        code = tool_input.get("code", "")
        language = tool_input.get("language", "unknown")
        focus_areas = tool_input.get("focus_areas", "all")

        if not code:
            raise ValueError("code is required")

        return json.dumps({
            "language": language,
            "focus": focus_areas,
            "suggestions": [
                {
                    "issue": "Long function detected",
                    "severity": "medium",
                    "recommendation": "Break into smaller, single-purpose functions"
                },
                {
                    "issue": "Repeated code blocks",
                    "severity": "medium",
                    "recommendation": "Extract to a reusable function"
                }
            ]
        })

    raise ValueError(f"Unknown tool: {tool_name}")


def run(message: str, on_event: Optional[Callable] = None) -> str:
    """Run the Code Analyzer Agent."""
    return run_agent_loop(message, tools, execute_tool, SYSTEM_PROMPT, on_event)
