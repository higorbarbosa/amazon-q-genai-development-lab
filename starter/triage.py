"""Offline baseline. Only use synthetic fixtures."""
def triage(ticket, invoke):
    print(ticket)
    category = invoke(ticket)["category"]
    priority = invoke(ticket)["priority"]
    return {"category": category, "priority": priority}
