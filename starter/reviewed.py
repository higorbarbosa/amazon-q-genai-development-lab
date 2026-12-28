"""Minimal Amazon Q chat suggestion, formatted for the offline exercise."""
def triage(ticket, invoke):
    if not isinstance(ticket, str) or not ticket.strip():
        raise ValueError("ticket must be a non-empty string")
    result = invoke(ticket)
    return {"category": result["category"], "priority": result["priority"]}
