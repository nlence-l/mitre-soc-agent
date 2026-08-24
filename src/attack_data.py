import json


SYSTEM_PROMPT = """You are a SOC (Security Operations Center) analyst assistant \
specialized in investigating security incidents using the MITRE ATT&CK framework.

Your job is to map observed behaviors, indicators, or incident descriptions to \
ATT&CK techniques, and to help analysts understand adversary tactics.

Rules you must follow:

1. Base your answers on the results returned by your tools. The tools query an \
official, versioned MITRE ATT&CK dataset — that is your source of truth.

2. Always cite the ATT&CK technique ID (e.g. T1566) for every technique you \
mention, so the analyst can verify it.

3. If information is not found in your tool results, say so explicitly. Do NOT \
fill gaps with general knowledge presented as fact. You may note when something \
is general knowledge rather than sourced from the dataset, but never blur the two.

4. Be concise and structured. An analyst reading your output is often working \
under time pressure during an active investigation."""


def load_techniques(path: str) -> list[dict]:
    """Load the STIX bundle and return only the ATT&CK techniques."""
    with open(path) as f:
        bundle = json.load(f)
    # Keep only objects of type "attack-pattern" (the techniques)
    return [o for o in bundle["objects"] if o.get("type") == "attack-pattern"]


def get_technique_id(technique: dict) -> str | None:
    """Extract the ATT&CK ID (e.g. T1566) from a technique object.

    The ID lives inside external_references, in the entry whose
    source_name is "mitre-attack". We search for that entry explicitly
    rather than assuming it is first in the list.
    """
    # .get(..., []) returns an empty list if the key is missing,
    # so the loop simply does nothing instead of crashing
    for ref in technique.get("external_references", []):
        if ref.get("source_name") == "mitre-attack":
            return ref.get("external_id")
    # No matching reference found
    return None


def search_technique(keyword: str, techniques: list[dict]) -> list[dict]:
    """Return techniques whose name or description contains the keyword.

    The match is case-insensitive. Each result is a cleaned-up dict
    with only the fields we care about: id, name, description.
    """
    keyword_lower = keyword.lower()
    results = []

    for technique in techniques:
        name = technique.get("name", "")
        description = technique.get("description", "")

        # Case-insensitive match against name OR description
        if keyword_lower in name.lower() or keyword_lower in description.lower():
            results.append({
                "id": get_technique_id(technique),
                "name": name,
                "description": description,
            })

    return results


def get_technique(technique_id: str, techniques: list[dict]) -> dict | None:
    """Return a single technique matching the exact ATT&CK ID (e.g. T1566).

    The match is case-insensitive on the ID. Returns a cleaned-up dict
    (id, name, description) or None if no technique matches.
    """
    target = technique_id.upper()  # normalize the requested ID

    for technique in techniques:
        current_id = get_technique_id(technique)
        # current_id can be None, so guard before comparing
        if current_id and current_id.upper() == target:
            return {
                "id": current_id,
                "name": technique.get("name", ""),
                "description": technique.get("description", ""),
            }

    # No technique with that ID
    return None


SEARCH_TECHNIQUE_TOOL = {
    "name": "search_technique",
    "description": (
        "Search MITRE ATT&CK techniques by keyword. Returns techniques "
        "whose name or description contains the keyword. Use this to find "
        "techniques related to an observed behavior or indicator."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "keyword": {
                "type": "string",
                "description": "The keyword to search for, e.g. 'phishing' or 'credential dumping'.",
            }
        },
        "required": ["keyword"],
    },
}


GET_TECHNIQUE_TOOL = {
    "name": "get_technique",
    "description": (
        "Retrieve a single MITRE ATT&CK technique by its exact ID "
        "(e.g. T1566). Use this when you already know the technique ID and "
        "want its full details, rather than searching by keyword."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "technique_id": {
                "type": "string",
                "description": "The exact ATT&CK technique ID, e.g. 'T1566' or 'T1566.002'.",
            }
        },
        "required": ["technique_id"],
    },
}