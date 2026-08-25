import asyncio
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, AssistantMessage, TextBlock


async def main():
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5",
        # Required: without this, the SDK does NOT load filesystem settings,
        # including Skills — this is the exact pitfall we discussed earlier.
        setting_sources=["project"],
        # Required: "Skill" must be explicitly allowed for skill activation.
        allowed_tools=["Skill"],
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query("Hello!")

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text, end="")


if __name__ == "__main__":
    asyncio.run(main())
