
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import (
    llm,
    MEDICINES,
    save_order
)


class Order(BaseModel):
    """A medicine order received from a customer."""

    name: str = Field(description="Customer's name")

    medicine: Literal[
        "paracetamol",
        "cetirizine",
        "vitamin c",
        "antacid",
        "amoxicillin",
        "omeprazole"
    ] = Field(description="Medicine name")

    qty: int = Field(description="Required quantity", ge=1)

    date: str = Field(description="Order date")

    order_type: Literal[
        "pickup",
        "delivery"
    ] = Field(description="Pickup or delivery")


class MedicalState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str


extractor = llm.with_structured_output(Order)


def sales(state: MedicalState) -> dict:
    """Extract customer and medicine order details."""

    order = extractor.invoke(state["message"])

    medicine = order.medicine.lower()

    details = MEDICINES[medicine]

    total = details["price"] * order.qty

    return {
        "order": {
            **order.model_dump(),
            "total": total,
            "prescription_required": details["prescription"]
        }
    }


def owner_approval(state: MedicalState) -> dict:
    """Pause and ask the pharmacist or owner for approval."""

    order = state["order"]

    decision = interrupt({
        "question": "Verify medicine availability and prescription requirements. Approve this order?",
        "order": order
    })

    return {
        "approved": str(decision).strip().lower() in ("yes", "y")
    }


def operations(state: MedicalState) -> dict:
    """Save the order only after approval and verification."""

    o = state["order"]

    save_order(o)

    return {
        "reply": (
            f"Thank you, {o['name']}! "
            f"Your order for {o['qty']} x {o['medicine']} "
            f"has been confirmed. "
            f"Total amount: Rs. {o['total']}. "
            f"Order type: {o['order_type']}."
        )
    }


def decline(state: MedicalState) -> dict:
    """Decline an unapproved order."""

    return {
        "reply": (
            "Sorry, we cannot confirm your medicine order "
            "at this time. Please contact Sailesh Medicals "
            "for further assistance."
        )
    }


def after_approval(state: MedicalState) -> str:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(MedicalState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")

builder.add_edge("sales", "owner_approval")

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
