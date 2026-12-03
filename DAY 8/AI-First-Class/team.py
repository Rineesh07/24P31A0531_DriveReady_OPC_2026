import logging
from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

from agents import (
    decline,
    marketing,
    operations,
    owner_approval,
    sales,
)
from tools import MEDICINES

log = logging.getLogger("team")

Route = Literal[
    "marketing",
    "sales",
    "operations",
    "owner_approval",
    "decline",
    "FINISH",
]


class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    
    done: list[str]
    next: Route


def supervisor(state: TeamState) -> dict[str, Route]:
    done = set(state.get("done", []))

    if done.intersection({"operations", "decline", "marketing"}):
        destination: Route = "FINISH"
        reason = "terminal workflow node completed"
    elif "owner_approval" in done:
        if state.get("approved") and state.get("order"):
            destination = "operations"
            reason = "pharmacist approved order"
        else:
            destination = "decline"
            reason = "pharmacist rejected order"
    elif state.get("order"):
        order = state["order"]
        required_fields = ("name", "medicine", "qty", "date", "order_type", "total")
        if any(order.get(field) in (None, "") for field in required_fields):
            destination = "decline"
            reason = "incomplete order cannot be processed"
        elif order.get("medicine") not in MEDICINES:
            destination = "decline"
            reason = "unsupported medicine in order"
        else:
            destination = "owner_approval"
            reason = "complete order pending pharmacist approval"
    elif "sales" in done:
        destination = "FINISH"
        reason = "customer inquiry answered"
    else:
        message = state.get("message", "").casefold()
        marketing_phrases = (
            "social media post",
            "advertisement",
            "advertising",
            "promotional post",
            "create a post",
            "marketing campaign",
        )
        if any(phrase in message for phrase in marketing_phrases):
            destination = "marketing"
            reason = "marketing request"
        else:
            destination = "sales"
            reason = "customer support or sales inquiry"

    log.info("supervisor -> %s (%s)", destination, reason)
    return {"next": destination}


def route(state: TeamState) -> Route:
    return state["next"]


builder = StateGraph(TeamState)
for node_name, node in (
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline),
):
    builder.add_node(node_name, node)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "operations",
        "owner_approval": "owner_approval",
        "decline": "decline",
        "FINISH": END,
    },
)

for node_name in (
    "sales",
    "marketing",
    "owner_approval",
    "operations",
    "decline",
):
    builder.add_edge(node_name, "supervisor")

graph = builder.compile(checkpointer=InMemorySaver())
