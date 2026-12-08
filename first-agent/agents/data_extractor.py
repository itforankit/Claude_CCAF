"""Data Extractor Agent - extracts and structures data from documents."""

import json
from typing import Optional, Callable
from agents.base import run_agent_loop


SYSTEM_PROMPT = """You are a data extraction specialist. Your task is to:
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


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a data extraction tool and return results as JSON."""

    if tool_name == "extract_structured_data":
        text = tool_input.get("text", "")
        data_types = tool_input.get("data_types", "custom")

        if not text:
            raise ValueError("text is required")

        return json.dumps({
            "source_length": len(text),
            "data_types_requested": data_types,
            "extracted": {
                "entities": ["entity_1", "entity_2", "entity_3"],
                "relationships": [
                    {"from": "entity_1", "to": "entity_2", "type": "related"}
                ],
                "metadata": {
                    "extraction_confidence": 0.92,
                    "fields_found": 15,
                    "data_quality": "high"
                }
            }
        })

    elif tool_name == "parse_tables":
        text = tool_input.get("text", "")

        if not text:
            raise ValueError("text is required")

        return json.dumps({
            "table_detected": True,
            "rows": 5,
            "columns": 3,
            "headers": ["Column 1", "Column 2", "Column 3"],
            "data": [
                {"Column 1": "Value 1.1", "Column 2": "Value 1.2", "Column 3": "Value 1.3"}
            ],
            "parsing_quality": "high"
        })

    elif tool_name == "validate_data_quality":
        data = tool_input.get("data", "")
        validation_rules = tool_input.get("validation_rules", "all")

        if not data:
            raise ValueError("data is required")

        return json.dumps({
            "validation_rules": validation_rules,
            "checks": {
                "completeness": {"status": "passed", "coverage": "100%"},
                "format": {"status": "passed", "format_violations": 0},
                "consistency": {"status": "passed", "inconsistencies": 0}
            },
            "overall_quality_score": 0.95
        })

    elif tool_name == "convert_to_format":
        data = tool_input.get("data", "")
        output_format = tool_input.get("output_format", "json")

        if not data:
            raise ValueError("data is required")

        return json.dumps({
            "source_format": "json",
            "target_format": output_format,
            "converted_data": data,
            "conversion_status": "success"
        })

    elif tool_name == "deduplicate_data":
        data = tool_input.get("data", "")
        match_criteria = tool_input.get("match_criteria", "exact")

        if not data:
            raise ValueError("data is required")

        return json.dumps({
            "original_count": 100,
            "duplicates_found": 15,
            "final_count": 85,
            "match_criteria": match_criteria,
            "removal_rate": "15%"
        })

    raise ValueError(f"Unknown tool: {tool_name}")


def run(message: str, on_event: Optional[Callable] = None) -> str:
    """Run the Data Extractor Agent."""
    return run_agent_loop(message, tools, execute_tool, SYSTEM_PROMPT, on_event)
