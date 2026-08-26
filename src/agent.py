# NOTE: hand-written agentic loop using the raw Anthropic Messages API
# (no Agent SDK). Kept as a reference: it shows the tool-use mechanism
# explicitly (stop_reason check, manual tool routing, message history
# accumulation) before it was abstracted away by the Claude Agent SDK
# in agent_sdk.py. Superseded for actual use, but demonstrates the
# underlying protocol this project is built on.

import os
import json
from dotenv import load_dotenv
from anthropic import Anthropic

from attack_data import (
    load_techniques,
    search_technique,
    get_technique,
    SEARCH_TECHNIQUE_TOOL,
    GET_TECHNIQUE_TOOL,
    SYSTEM_PROMPT

)

load_dotenv()
client = Anthropic()

# Load the ATT&CK data once at startup
techniques = load_techniques("../data/enterprise-attack.json")


def execute_tool(block):
    """Run the tool Claude requested and return a tool_result dict.

    'block' is a tool_use block: it carries the tool name, the input
    Claude chose, and the id we must echo back in the result.
    """
    if block.name == "search_technique":
        keyword = block.input["keyword"]
        results = search_technique(keyword, techniques)
        trimmed = results[:10]  # cap results to keep the context manageable
        content = json.dumps(trimmed)

    elif block.name == "get_technique":
        technique_id = block.input["technique_id"]
        result = get_technique(technique_id, techniques)
        # result may be None if the ID doesn't exist — tell Claude clearly
        if result is None:
            content = json.dumps({"error": f"No technique found with ID {technique_id}"})
        else:
            content = json.dumps(result)

    else:
        # Defensive: Claude asked for a tool we don't know
        content = json.dumps({"error": f"Unknown tool: {block.name}"})

    return {
        "type": "tool_result",
        "tool_use_id": block.id,
        "content": content,
    }


def run_agent(user_question, max_turns=10):
    """Run the agentic loop until Claude gives a final answer."""
    messages = [{"role": "user", "content": user_question}]

    for turn in range(max_turns):
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=[SEARCH_TECHNIQUE_TOOL, GET_TECHNIQUE_TOOL],
            messages=messages,
        )

        # Always record Claude's response in the history
        messages.append({"role": "assistant", "content": response.content})

        # If Claude did NOT ask for a tool, it's the final answer: stop
        if response.stop_reason != "tool_use":
            # Print the final text answer and leave
            for block in response.content:
                if block.type == "text":
                    print(block.text)
            return

        # Otherwise, execute every tool Claude requested this turn
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[tool call] {block.name}({block.input})")  # trace
                tool_results.append(execute_tool(block))

        # Send all results back as one user message, then loop again
        messages.append({"role": "user", "content": tool_results})

    # Safety net: we exhausted max_turns without a final answer
    print("[warning] Reached max turns without a final answer.")


if __name__ == "__main__":
    run_agent("Find phishing techniques, then give me the full details of T1566.")
    # run_agent("Which APT groups are known for using spearphishing?")