---
name: incident-report
description: Use this skill whenever the user describes a security incident, a suspicious behavior, or asks for an ATT&CK-based investigation report. It defines the structure and rules for producing a SOC investigation report.
---

When asked to investigate an incident description, produce a structured
investigation report in Markdown with these sections:

## Observed Behaviors
List each distinct behavior mentioned in the incident, in plain language.

## Mapped ATT&CK Techniques
For each behavior, list the matching technique(s) with their ID (e.g. T1566.001),
name, and a one-line justification for the match. Use your search_technique and
get_technique tools to find and confirm these — never invent a technique ID.

## Tactics Involved
List the ATT&CK tactics (e.g. Initial Access, Execution) represented by the
mapped techniques.

## Analyst Notes
Any gaps, ambiguities, or behaviors that don't map cleanly to a known technique.
Be explicit about anything you cannot confirm from your tools.
