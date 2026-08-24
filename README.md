# mitre-soc-agent

A SOC-oriented investigation agent that maps observed behaviors and indicators to
[MITRE ATT&CK](https://attack.mitre.org/) techniques, built on Claude with tool use.

The agent runs an autonomous reasoning loop: given a question, it decides which
tools to call, queries an official versioned ATT&CK dataset, and grounds its
answers in the returned data rather than in unverifiable model memory.

## Why this project

In a security context, an assistant that blends verified data with its own
recollection is dangerous: it can present unsourced or outdated claims as fact.
This agent is designed for **traceability** — every technique it cites comes with
its ATT&CK ID, and it is instructed to state explicitly when information falls
outside its tool results instead of filling the gap from memory.

## How it works

The agent is built on the Anthropic Messages API with tool use. The core is a
hand-written agentic loop:

1. The user asks a question.
2. Claude decides whether to call a tool.
3. If it does, the code executes the tool and returns the result.
4. The loop repeats until Claude produces a final answer.

A system prompt frames the agent as a SOC analyst and enforces the reliability
rules (source answers from tools, cite technique IDs, flag out-of-scope requests).

## Tools

| Tool | Purpose |
|------|---------|
| `search_technique` | Keyword search across ATT&CK techniques (name and description). Returns a list of matches. |
| `get_technique` | Exact lookup of a single technique by its ATT&CK ID (e.g. `T1566`). |

## Project structure

```
mitre-soc-agent/
├── data/                     # ATT&CK STIX dataset (git-ignored, downloaded separately)
│   └── enterprise-attack.json
├── src/
│   ├── agent.py              # entry point: the agentic loop
│   └── attack_data.py        # data loading, tools, tool declarations, system prompt
├── .env.example              # template for the required API key
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

Requires Python 3.10+.

1. Clone the repo and create a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure your API key. Copy `.env.example` to `.env` and fill in your
   Anthropic API key:

   ```bash
   cp .env.example .env
   # then edit .env and set ANTHROPIC_API_KEY
   ```

4. Download the ATT&CK Enterprise dataset (v19.2) into `data/`:

   ```bash
   curl -L -o data/enterprise-attack.json \
     https://github.com/mitre-attack/attack-stix-data/releases/download/v19.2/enterprise-attack.json
   ```

## Usage

Run the agent from the `src/` directory:

```bash
cd src
python agent.py
```

The agent will run its reasoning loop, printing each tool call it makes before
producing a final answer.

## Data source

Techniques are loaded from the official
[MITRE ATT&CK STIX data](https://github.com/mitre-attack/attack-stix-data),
Enterprise matrix, version 19.2. Pinning a specific version keeps the project
reproducible.

## Disclaimer

This is a learning project. It is not a production security tool and should not
be relied on as the sole source for incident response decisions.