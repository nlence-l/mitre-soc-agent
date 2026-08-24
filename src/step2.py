import os
import json
from dotenv import load_dotenv
from anthropic import Anthropic

from attack_data import load_techniques, search_technique, SEARCH_TECHNIQUE_TOOL

load_dotenv()
client = Anthropic()

# Load the ATT&CK data once at startup
techniques = load_techniques("../data/enterprise-attack.json")

user_question = "What MITRE ATT&CK techniques are related to phishing?"

# We build the message history as a list we will keep extending
messages = [{"role": "user", "content": user_question}]

# --- First call: Claude decides to use the tool ---
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=1024,
    tools=[SEARCH_TECHNIQUE_TOOL],
    messages=messages,
)

# Add Claude's response (the tool_use request) to the history
messages.append({"role": "assistant", "content": response.content})

# --- Find the tool_use block and execute the real function ---
tool_results = []
for block in response.content:
    if block.type == "tool_use":
        if block.name == "search_technique":
            keyword = block.input["keyword"]
            # Run OUR function — this is the part Claude never does itself
            results = search_technique(keyword, techniques)
            # Keep only the first 10 to avoid flooding the context
            trimmed = results[:10]
            # Package the result, tagged with the SAME id as the request
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(trimmed),
            })

# Send the tool results back as a new user message
messages.append({"role": "user", "content": tool_results})

# --- Second call: Claude formulates its final answer using the results ---
final_response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=1024,
    tools=[SEARCH_TECHNIQUE_TOOL],
    messages=messages,
)

# Print Claude's final text answer
for block in final_response.content:
    if block.type == "text":
        print(block.text)