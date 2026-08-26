import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from claude_agent_sdk import (
    ClaudeSDKClient,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
)

from attack_data import SYSTEM_PROMPT


async def main():
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5",
        system_prompt=SYSTEM_PROMPT,
        setting_sources=["project"],
        # Connect to the standalone MCP server as a subprocess over stdio,
        # instead of running the tools in-process.
        mcp_servers={
            "attack": {
                "type": "stdio",
                "command": "python",
                "args": ["src/mcp_server.py"],
            }
        },
        allowed_tools=[
            "Skill",
            "mcp__attack__search_technique_tool",
            "mcp__attack__get_technique_tool",
        ],
        max_turns=10,
    )

    incident = (
        "A user received an email with an Office attachment. After opening it, "
        "a suspicious PowerShell process launched and attempted to connect to "
        "an unknown external IP address."
    )

    report_text = ""

    async with ClaudeSDKClient(options=options) as client:
        await client.query(
            f"Investigate this incident and produce a report:\n\n{incident}"
        )

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text, end="")
                        report_text += block.text

    with open("test_report.md", "w") as f:
        f.write(report_text)


if __name__ == "__main__":
    asyncio.run(main())