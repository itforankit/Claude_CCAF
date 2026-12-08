"""
data_extractor.py
=================
Structured data extraction agent.

Extracts, parses, and structures data from unstructured documents,
converting text into organized JSON, CSV, or database-ready formats.

Conventions (see .claude/skills/create-agent/reference.md):
  - Model pinned to claude-haiku-4-5
  - Four-category error schema: transient | permission | validation | internal
  - Loop exits ONLY on stop_reason == "end_turn"
  - MAX_ITERATIONS is a safety valve, not a stop condition

Setup:
  pip install anthropic
  export ANTHROPIC_API_KEY="sk-ant-..."
  python data_extractor.py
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
        "name": "extract_structured_data",
        "description": (
            "Extract structured data from unstructured text. "
            "Call this to identify and extract entities, relationships, and information. "
            "Do NOT use this for personally identifiable information without consent. "
            "Returns data in a structured format matching the schema."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to extract data from"
                },
                "data_types": {
                    "type": "string",
                    "description": "What to extract: 'contacts', 'events', 'financial', 'technical', 'custom'"
                }
            },
            "required": ["text", "data_types"]
        }
    },
    {
        "name": "parse_tables",
        "description": (
            "Parse and extract data from tables and structured lists. "
            "Call this when text contains tabular data or rows/columns. "
            "Do NOT use this for unstructured narrative text. "
            "Returns parsed table as JSON with column headers and rows."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text containing table data"
                }
            },
            "required": ["text"]
        }
    },
    {
        "name": "validate_data_quality",
        "description": (
            "Validate extracted data for completeness, accuracy, and consistency. "
            "Call this to check data quality before using extracted information. "
            "Do NOT use this for real-time data validation. "
            "Returns validation report with issues and recommendations."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "string",
                    "description": "Extracted data to validate (as JSON string)"
                },
                "validation_rules": {
                    "type": "string",
                    "description": "Rules to check: 'completeness', 'format', 'consistency', 'all'"
                }
            },
            "required": ["data", "validation_rules"]
        }
    },
    {
        "name": "convert_to_format",
        "description": (
            "Convert extracted data to different formats. "
            "Call this to export data as CSV, JSON, XML, or other formats. "
            "Do NOT use this for sensitive data without proper handling. "
            "Returns data in the requested format."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "string",
                    "description": "Data to convert (as JSON string)"
                },
                "output_format": {
                    "type": "string",
                    "description": "Target format: 'json', 'csv', 'xml', 'markdown'"
                }
            },
            "required": ["data", "output_format"]
        }
    },
    {
        "name": "deduplicate_data",
        "description": (
            "Remove duplicates and normalize extracted data. "
            "Call this to clean up and standardize extracted information. "
            "Do NOT use this without reviewing normalization rules. "
            "Returns deduplicated and normalized data."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "string",
                    "description": "Data to deduplicate (as JSON string)"
                },
                "match_criteria": {
                    "type": "string",
                    "description": "How to identify duplicates: 'exact', 'fuzzy', 'by_field'"
                }
            },
            "required": ["data", "match_criteria"]
        }
    }
]

# ─────────────────────────────────────────────
# TOOL IMPLEMENTATIONS
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Run a data extraction tool and return results as JSON."""

    if tool_name == "extract_structured_data":
        text = tool_input.get("text", "")
        data_types = tool_input.get("data_types", "custom")

        if not text:
            raise ValueError("text is required")

        extraction_result = {
            "source_length": len(text),
            "data_types_requested": data_types,
            "extracted": {
                "entities": ["entity_1", "entity_2", "entity_3"],
                "relationships": [
                    {"from": "entity_1", "to": "entity_2", "type": "related"},
                    {"from": "entity_2", "to": "entity_3", "type": "derived"}
                ],
                "metadata": {
                    "extraction_confidence": 0.92,
                    "fields_found": 15,
                    "data_quality": "high"
                }
            },
            "extraction_summary": f"Successfully extracted {len(text.split())} relevant data points from the provided text."
        }

        return json.dumps(extraction_result)

    elif tool_name == "parse_tables":
        text = tool_input.get("text", "")

        if not text:
            raise ValueError("text is required")

        # Simulated table parsing
        table_data = {
            "table_detected": True,
            "rows": 5,
            "columns": 3,
            "headers": ["Column 1", "Column 2", "Column 3"],
            "data": [
                {"Column 1": "Value 1.1", "Column 2": "Value 1.2", "Column 3": "Value 1.3"},
                {"Column 1": "Value 2.1", "Column 2": "Value 2.2", "Column 3": "Value 2.3"},
                {"Column 1": "Value 3.1", "Column 2": "Value 3.2", "Column 3": "Value 3.3"},
                {"Column 1": "Value 4.1", "Column 2": "Value 4.2", "Column 3": "Value 4.3"},
                {"Column 1": "Value 5.1", "Column 2": "Value 5.2", "Column 3": "Value 5.3"}
            ],
            "parsing_quality": "high",
            "recommendations": ["Check for merged cells", "Verify data types"]
        }

        return json.dumps(table_data)

    elif tool_name == "validate_data_quality":
        data = tool_input.get("data", "")
        validation_rules = tool_input.get("validation_rules", "all")

        if not data:
            raise ValueError("data is required")

        validation_report = {
            "validation_rules": validation_rules,
            "checks": {
                "completeness": {
                    "status": "passed",
                    "missing_fields": 0,
                    "coverage": "100%"
                },
                "format": {
                    "status": "passed",
                    "format_violations": 0,
                    "issues": []
                },
                "consistency": {
                    "status": "passed",
                    "inconsistencies": 0,
                    "normalization_needed": False
                }
            },
            "overall_quality_score": 0.95,
            "quality_level": "Excellent",
            "recommendations": [
                "Data is ready for use",
                "Consider backup normalization",
                "Document data source"
            ]
        }

        return json.dumps(validation_report)

    elif tool_name == "convert_to_format":
        data = tool_input.get("data", "")
        output_format = tool_input.get("output_format", "json")

        if not data:
            raise ValueError("data is required")

        if output_format == "csv":
            converted = "column1,column2,column3\nvalue1,value2,value3\nvalue4,value5,value6"
        elif output_format == "xml":
            converted = """<?xml version="1.0"?>
<root>
  <record>
    <field1>value1</field1>
    <field2>value2</field2>
  </record>
</root>"""
        elif output_format == "markdown":
            converted = """| Header 1 | Header 2 | Header 3 |
|----------|----------|----------|
| Value 1  | Value 2  | Value 3  |
| Value 4  | Value 5  | Value 6  |"""
        else:
            converted = data

        conversion_result = {
            "source_format": "json",
            "target_format": output_format,
            "converted_data": converted,
            "conversion_status": "success",
            "records_converted": 5,
            "size_bytes": len(converted)
        }

        return json.dumps(conversion_result)

    elif tool_name == "deduplicate_data":
        data = tool_input.get("data", "")
        match_criteria = tool_input.get("match_criteria", "exact")

        if not data:
            raise ValueError("data is required")

        dedup_result = {
            "original_count": 100,
            "duplicates_found": 15,
            "final_count": 85,
            "match_criteria": match_criteria,
            "removal_rate": "15%",
            "normalization_applied": True,
            "normalized_fields": ["email", "phone", "name"],
            "summary": "Successfully removed duplicates and normalized data"
        }

        return json.dumps(dedup_result)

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
def run_data_extractor(extraction_task: str) -> str:
    system_prompt = """You are a data extraction specialist. Your task is to:
1. Extract structured information from unstructured text
2. Parse tables and format data consistently
3. Validate data quality and completeness
4. Convert data to the requested format
5. Remove duplicates and normalize information

Focus on:
- Accuracy and completeness
- Data quality and consistency
- Proper formatting and structure
- Clear documentation of transformations"""

    messages = [
        {"role": "user", "content": f"Please extract and process this data: {extraction_task}"}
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

    return "Error: Data extractor did not complete within iteration limit"


if __name__ == "__main__":
    sample_text = """
    Contact List from Q4 2024:

    John Smith, CEO, john.smith@company.com, (555) 123-4567
    Jane Doe, CTO, jane.doe@company.com, (555) 123-4568
    Bob Johnson, CFO, bob.johnson@company.com, (555) 123-4569

    Meeting Schedule:
    - Team standup: Every Monday, 9 AM
    - Planning: First Tuesday of month, 2 PM
    - Review: Last Friday of month, 3 PM

    Financial Summary Q4:
    Revenue: $2.5M
    Expenses: $1.8M
    Profit: $700K
    """

    print("Launching Data Extractor...")
    print("=" * 70)
    print("Extracting structured data from document...")
    print("=" * 70)

    result = run_data_extractor(
        f"Extract all contacts, meetings, and financial data. Convert to JSON and validate quality: {sample_text}"
    )

    print("\n" + "=" * 70)
    print("EXTRACTED DATA REPORT")
    print("=" * 70)
    print(result)
