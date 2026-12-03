import json
import logging
import re
import uuid
from datetime import date, datetime
from typing import Optional

from langgraph.types import interrupt
from pydantic import BaseModel, Field, field_validator

from tools import (
    InsufficientStockError,
    MEDICINES,
    check_medicine_availability,
    find_medicine,
    get_business_hours_status,
    get_available_stock,
    get_llm,
    get_medicine_price,
    save_order,
    search_faq,
    suggest_medicine,
)

log = logging.getLogger("team")


class OrderDetails(BaseModel):
    name: Optional[str] = None
    medicine: Optional[str] = None
    qty: Optional[int] = Field(default=None, ge=1)
    date: Optional[str] = None
    order_type: Optional[str] = None

    @field_validator("date")
    @classmethod
    def validate_order_date(cls, value):
        if value is None:
            return value
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("Date must use YYYY-MM-DD format.")
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("Date must be a valid calendar date.") from exc
        if parsed.isoformat() != value:
            raise ValueError("Date must use YYYY-MM-DD format.")
        if parsed < date.today():
            raise ValueError("Order date cannot be in the past.")
        return value


def _with_done(state, node_name, update):
    done = list(state.get("done", []))
    if node_name not in done:
        done.append(node_name)
    return {**update, "done": done}


def extract_order(message):
    prompt = f"""
Extract medicine order details from the customer message.

Return only valid JSON with these exact keys:
{{
    "name": null,
    "medicine": null,
    "qty": null,
    "date": null,
    "order_type": null
}}

Rules:
- Do not invent missing information.
- Supported medicines: {list(MEDICINES.keys())}
- Medicine must match one of the supported names exactly.
- Quantity must be a positive integer.
- Order type must be pickup or delivery.
- Date must be a valid YYYY-MM-DD date, not before today.
- Today's date is {date.today().isoformat()}.
- Convert a clearly stated relative date such as tomorrow into YYYY-MM-DD.
- If a detail is missing, return null for that field.
- A general medicine question is not an order.

Customer message:
{message}
"""
    try:
        response = get_llm().bind(
            response_format={"type": "json_object"}
        ).invoke(prompt)
        data = json.loads(response.content)
        return OrderDetails.model_validate(data)
    except Exception as exc:
        log.exception("Order extraction failed")
        raise ValueError(
            "I could not validate the order details. Please try again with "
            "the date in YYYY-MM-DD format."
        ) from exc


def sales(state):
    message = state["message"]
    query = message.casefold()
    order_words = (
        "order",
        "buy",
        "purchase",
        "i need",
        "i want",
        "place an order",
    )
    is_order = any(phrase in query for phrase in order_words)

    if is_order:
        is_open, closed_message = get_business_hours_status()
        if not is_open:
            return _with_done(
                state,
                "sales",
                {"reply": closed_message},
            )

    if not is_order and any(
        word in query
        for word in (
            "sunday",
            "timing",
            "opening",
            "closing",
            "working hours",
            "open",
            "shop open",
            "shop closed",
            "holiday",
            "delivery",
            "pickup",
            "pick up",
            "location",
            "address",
            "prescription",
            "hours",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "weekday",
            "weekdays",
        )
    ):
        return _with_done(state, "sales", {"reply": search_faq(message)})

    medicine = find_medicine(message)
    if medicine and not is_order:
        if any(word in query for word in ("price", "cost", "rate", "how much")):
            return _with_done(
                state, "sales", {"reply": get_medicine_price(medicine)}
            )
        if any(
            word in query
            for word in ("available", "availability", "stock", "in stock", "have")
        ):
            return _with_done(
                state,
                "sales",
                {"reply": check_medicine_availability(medicine)},
            )

    if is_order:
        try:
            details = extract_order(message)
        except ValueError as exc:
            return _with_done(state, "sales", {"reply": str(exc)})

        mentioned_medicine = find_medicine(message)
        if not mentioned_medicine:
            suggestion = suggest_medicine(message)
            reply = (
                f"Did you mean {suggestion}? Please confirm the medicine name."
                if suggestion
                else "Please provide the exact name of a supported medicine."
            )
            return _with_done(state, "sales", {"reply": reply})

        details.medicine = mentioned_medicine
        details.order_type = (
            details.order_type.strip().lower() if details.order_type else None
        )
        if details.order_type not in {"pickup", "delivery"}:
            details.order_type = None

        order_data = details.model_dump()
        missing = [
            field
            for field, value in order_data.items()
            if value is None or (field == "name" and not value.strip())
        ]
        if missing:
            fields = ", ".join(missing)
            return _with_done(
                state,
                "sales",
                {
                    "reply": (
                        "I can help you place the order. "
                        f"Please provide: {fields}."
                    )
                },
            )

        available = get_available_stock(mentioned_medicine)
        if details.qty > available:
            return _with_done(
                state,
                "sales",
                {
                    "reply": (
                        f"Insufficient stock of {mentioned_medicine}. "
                        f"Available quantity: {available}."
                    )
                },
            )

        inventory = MEDICINES[mentioned_medicine]
        order = {
            **details.model_dump(),
            "total": inventory["price"] * details.qty,
            "prescription_required": inventory["prescription"],
            "prescription_verified": False,
            "order_id": str(uuid.uuid4()),
        }
        return _with_done(
            state,
            "sales",
            {
                "order": order,
                "reply": (
                    f"Order details received for {details.name}. "
                    f"{mentioned_medicine} is available "
                    f"(available stock: {available}). "
                    f"Quantity: {details.qty}, "
                    f"Total: Rs. {order['total']}."
                ),
            },
        )

    suggestion = suggest_medicine(message)
    if suggestion and any(
        word in query for word in ("price", "cost", "available", "stock", "medicine")
    ):
        reply = f"Did you mean {suggestion}? Please confirm the medicine name."
        return _with_done(state, "sales", {"reply": reply})

    try:
        response = get_llm().invoke(
            [
                (
                    "system",
                    "You are a polite customer support assistant for "
                    "Sailesh Medicals. Do not invent medicine prices, stock, "
                    "shop timings or medical advice. Never diagnose, prescribe "
                    "medicines or suggest dosages. Refer medical questions to "
                    "a qualified pharmacist.",
                ),
                ("human", message),
            ]
        )
        reply = response.content
    except Exception:
        log.exception("General response failed")
        reply = "Sorry, I could not process that request. Please try again."
    return _with_done(state, "sales", {"reply": reply})


def marketing(state):
    try:
        response = get_llm().invoke(
            [
                (
                    "system",
                    "You create truthful promotional content for Sailesh "
                    "Medicals. Do not invent prices, discounts, stock, "
                    "medical claims, or guarantees.",
                ),
                ("human", state["message"]),
            ]
        )
        post = response.content
        update = {"post": post, "reply": post}
    except Exception:
        log.exception("Marketing response failed")
        update = {
            "reply": (
                "Sorry, I could not create that promotional content. "
                "Please try again."
            )
        }
    return _with_done(state, "marketing", update)


def owner_approval(state):
    order = state["order"]
    answer = interrupt(
        {
            "question": "Has the pharmacist approved this order?",
            "order": order,
        }
    )
    approved = str(answer).strip().casefold() in {"yes", "y"}

    if approved:
        updated_order = dict(order)
        if order["prescription_required"]:
            updated_order["prescription_verified"] = True
        update = {"order": updated_order, "approved": True}
    else:
        update = {"approved": False}
    return _with_done(state, "owner_approval", update)


def operations(state):
    order = state["order"]
    medicine = order["medicine"]

    is_open, closed_message = get_business_hours_status()
    if not is_open:
        return _with_done(state, "operations", {"reply": closed_message})

    if not state.get("approved"):
        update = {"reply": "The order requires pharmacist approval."}
        return _with_done(state, "operations", update)

    if medicine not in MEDICINES:
        update = {"reply": "The order contains an unsupported medicine."}
        return _with_done(state, "operations", update)
    if (
        order["prescription_required"]
        and not order["prescription_verified"]
    ):
        update = {
            "reply": "The prescription must be verified by the pharmacist."
        }
        return _with_done(state, "operations", update)

    try:
        saved = save_order(order)
    except InsufficientStockError as exc:
        update = {"reply": str(exc)}
        return _with_done(state, "operations", update)
    except Exception:
        log.exception("Order saving failed")
        update = {
            "reply": "The order could not be saved. Please try again."
        }
        return _with_done(state, "operations", update)

    if not saved:
        update = {
            "reply": (
                "This order was already processed; inventory was not "
                "deducted again."
            )
        }
        return _with_done(state, "operations", update)

    approval_text = (
        "Verified" if order["prescription_verified"] else "Not required"
    )
    invoice = (
        "INVOICE - Sailesh Medicals\n"
        f"Customer: {order['name']}\n"
        f"Medicine: {medicine}\n"
        f"Quantity: {order['qty']}\n"
        f"Order Date: {order['date']}\n"
        f"Order Type: {order['order_type']}\n"
        f"Total: Rs. {order['total']}\n"
        f"Prescription Verification: {approval_text}"
    )
    return _with_done(
        state,
        "operations",
        {
            "invoice": invoice,
            "reply": (
                f"Your order has been saved successfully, {order['name']}!\n\n"
                f"{invoice}"
            ),
        },
    )


def decline(state):
    return _with_done(
        state,
        "decline",
        {
            "reply": (
                "The order has not been approved. "
                "Please contact Sailesh Medicals for assistance."
            )
        },
    )
