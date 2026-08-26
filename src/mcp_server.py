import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.mcpserver import MCPServer
from attack_data import load_techniques, search_technique, get_technique

DATA_PATH = Path(__file__).parent.parent / "data" / "enterprise-attack.json"
techniques = load_techniques(str(DATA_PATH))

# Create the MCP server instance. This name identifies the server to clients.
mcp = MCPServer("attack-tools")


@mcp.tool()
def search_technique_tool(keyword: str) -> list[dict]:
    """Search MITRE ATT&CK techniques by keyword. Returns techniques whose
    name or description contains the keyword. Use this to find techniques
    related to an observed behavior or indicator."""
    results = search_technique(keyword, techniques)
    return results[:10]


@mcp.tool()
def get_technique_tool(technique_id: str) -> dict:
    """Retrieve a single MITRE ATT&CK technique by its exact ID (e.g. T1566).
    Use this when you already know the technique ID and want its full
    details, rather than searching by keyword."""
    result = get_technique(technique_id, techniques)
    if result is None:
        return {"error": f"No technique found with ID {technique_id}"}
    return result


if __name__ == "__main__":
    mcp.run()