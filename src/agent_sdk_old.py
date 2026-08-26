# NOTE: this is the in-process MCP tool implementation, using
# create_sdk_mcp_server + @tool (tools run inside this same Python
# process, via tools_sdk.py). Superseded by agent_sdk.py, which
# connects to the standalone MCP server (mcp_server.py) as a separate
# process over stdio instead. Kept to compare both approaches — see
# the project README for the trade-offs between in-process and
# standalone MCP servers.

import sys
import asyncio
from pathlib import Path

# Make sure "src/" is importable regardless of the working directory
# this script is launched from — required because the SDK itself must
# be launched from the project root (to find .claude/skills/).
sys.path.insert(0, str(Path(__file__).parent))

from claude_agent_sdk import (
    ClaudeSDKClient,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
    create_sdk_mcp_server,
)

from tools_sdk import search_technique_tool, get_technique_tool
from attack_data import SYSTEM_PROMPT


# Package our two tools into an in-process MCP server
server = create_sdk_mcp_server(
    name="attack-tools",
    version="1.0.0",
    tools=[search_technique_tool, get_technique_tool],
)


async def main():
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5",
        system_prompt=SYSTEM_PROMPT,
        setting_sources=["project"],  # required to discover .claude/skills/
        mcp_servers={"attack": server},
        allowed_tools=[
            "Skill",
            "mcp__attack__search_technique",
            "mcp__attack__get_technique",
        ],
        max_turns=10,
    )

    incident = (
        "A user received an email with an Office attachment. After opening it, "
        "a suspicious PowerShell process launched and attempted to connect to "
        "an unknown external IP address."
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query(
            f"Investigate this incident and produce a report:\n\n{incident}"
        )

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text, end="")


if __name__ == "__main__":
    asyncio.run(main())