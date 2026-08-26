# NOTE: this was the in-process tool implementation, used before migrating
# to the standalone MCP server (see mcp_server.py). Kept as a reference
# for comparing the two approaches — not used by agent_sdk.py anymore.

import json
from pathlib import Path
from claude_agent_sdk import tool

from attack_data import (
    load_techniques,
    search_technique as search_technique_fn,
    get_technique as get_technique_fn,
)

# Resolve the dataset path relative to this file's location, not the
# current working directory — this makes the script work whether it's
# launched from the project root or from src/.
DATA_PATH = Path(__file__).parent.parent / "data" / "enterprise-attack.json"

# Load the ATT&CK data once, shared by both tools
techniques = load_techniques(str(DATA_PATH))


@tool(
    "search_technique",
    "Search MITRE ATT&CK techniques by keyword. Returns techniques whose name "
    "or description contains the keyword. Use this to find techniques related "
    "to an observed behavior or indicator.",
    {"keyword": str},
)
async def search_technique_tool(args):
    results = search_technique_fn(args["keyword"], techniques)
    trimmed = results[:10]  # cap results to keep context manageable
    return {"content": [{"type": "text", "text": json.dumps(trimmed)}]}


@tool(
    "get_technique",
    "Retrieve a single MITRE ATT&CK technique by its exact ID (e.g. T1566). "
    "Use this when you already know the technique ID and want its full "
    "details, rather than searching by keyword.",
    {"technique_id": str},
)
async def get_technique_tool(args):
    result = get_technique_fn(args["technique_id"], techniques)
    if result is None:
        content = {"error": f"No technique found with ID {args['technique_id']}"}
    else:
        content = result
    return {"content": [{"type": "text", "text": json.dumps(content)}]}