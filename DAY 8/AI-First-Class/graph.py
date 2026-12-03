from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

from agents import decline, operations, owner_approval, sales
from tools import MEDICINES


class MedicalState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    done: list[str]


def after_sales(state: MedicalState) -> Literal["owner_approval", "finish"]:
    order = state.get("order")
    if not order:
        return "finish"
    medicine = order.get("medicine")
    if medicine not in MEDICINES:
        return "finish"
    return "owner_approval"


def after_approval(state: MedicalState) -> Literal["operations", "decline"]:
    return "operations" if state.get("approved") else "decline"


builder = StateGraph(MedicalState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")
builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "owner_approval": "owner_approval",
        "finish": END,
    },
)
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {"operations": "operations", "decline": "decline"},
)
builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(checkpointer=InMemorySaver())
