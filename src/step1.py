import os
from dotenv import load_dotenv
from anthropic import Anthropic

# Load variables from the .env file into the process environment
load_dotenv()

# Guard clause: fail early and clearly if the key is missing
if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError(
        "ANTHROPIC_API_KEY is missing. Check your .env file."
    )

# The SDK automatically picks up ANTHROPIC_API_KEY from the environment
client = Anthropic()

# First call: a simple message, no tools involved
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "En une phrase, qu'est-ce que MITRE ATT&CK ?"}
    ],
)

# response.content is a list of content blocks; print the text of the first one
print(response.content[0].text)