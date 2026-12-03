import csv
import hashlib
import json
import logging
import os
import re
import threading
import uuid
from datetime import date, datetime, time, timedelta

from dotenv import load_dotenv
from langchain_groq import ChatGroq

log = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

api_key = os.getenv("GROQ_API_KEY")
llm = None


def get_llm():
    global llm
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Set it in the environment or in "
            f"{os.path.join(BASE_DIR, '.env')} before starting the assistant."
        )
    if llm is None:
        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.2,
            max_retries=3,
            api_key=api_key,
        )
    return llm

MEDICINES = {
    "paracetamol": {"price": 20, "stock": 100, "prescription": False},
    "cetirizine": {"price": 15, "stock": 50, "prescription": False},
    "vitamin c": {"price": 30, "stock": 75, "prescription": False},
    "antacid": {"price": 25, "stock": 40, "prescription": False},
    "amoxicillin": {"price": 60, "stock": 20, "prescription": True},
    "omeprazole": {"price": 45, "stock": 30, "prescription": True},
}

PHARMACY_OPEN_DAYS = frozenset(range(6))
PHARMACY_OPEN_TIME = time(9, 0)
PHARMACY_CLOSE_TIME = time(21, 0)
PHARMACY_SUNDAY_HOURS = (
    (time(8, 0), time(12, 0)),
    (time(16, 0), time(20, 0)),
)

FILE_PATH = os.path.join(BASE_DIR, "orders.csv")
LEGACY_FILE_PATH = os.path.join(BASE_DIR, "data", "orders.csv")
FIELDNAMES = [
    "name",
    "medicine",
    "qty",
    "date",
    "order_type",
    "total",
    "prescription_required",
    "prescription_verified",
    "order_id",
]


class InsufficientStockError(ValueError):
    """Raised when an order exceeds the remaining inventory."""


_STORE_LOCK = threading.RLock()
_STORE_INITIALIZED = False


def _validate_iso_date(value):
    if not isinstance(value, str):
        raise ValueError("Order date must be a YYYY-MM-DD string.")
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Order date must be a valid YYYY-MM-DD date.") from exc
    if parsed.isoformat() != value:
        raise ValueError("Order date must use YYYY-MM-DD format.")
    if parsed < date.today():
        raise ValueError("Order date cannot be in the past.")


def _legacy_order_id(record):
    identity = {field: record.get(field, "") for field in FIELDNAMES[:-1]}
    payload = json.dumps(identity, sort_keys=True, ensure_ascii=True)
    return "legacy-" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _normalized_record(row):
    row = dict(row)
    extras = row.pop(None, None)

    if extras:
        # Older data/orders.csv rows have prescription_required as an extra
        # value after their shorter header.
        row.setdefault("prescription_required", extras[0])

    record = {field: row.get(field, "") for field in FIELDNAMES}
    medicine = str(record["medicine"]).strip().lower()
    record["medicine"] = medicine

    try:
        record["qty"] = str(int(record["qty"]))
    except (TypeError, ValueError):
        record["qty"] = ""

    if not record["prescription_verified"]:
        record["prescription_verified"] = "False"
    if not record["prescription_required"]:
        record["prescription_required"] = "False"
    if not record["order_id"]:
        record["order_id"] = _legacy_order_id(record)
    return record


def _read_csv(path):
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return []
    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            return []
        return [_normalized_record(row) for row in reader]


def _write_records(records):
    directory = os.path.dirname(FILE_PATH)
    os.makedirs(directory, exist_ok=True)
    temporary_path = FILE_PATH + ".tmp"
    with open(temporary_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(records)
    os.replace(temporary_path, FILE_PATH)


def _ensure_order_store():
    global _STORE_INITIALIZED
    if _STORE_INITIALIZED:
        return

    with _STORE_LOCK:
        if _STORE_INITIALIZED:
            return

        root_records = _read_csv(FILE_PATH)
        root_ids = {row["order_id"] for row in root_records}
        legacy_path = os.path.abspath(LEGACY_FILE_PATH)
        root_path = os.path.abspath(FILE_PATH)

        if legacy_path != root_path:
            for record in _read_csv(LEGACY_FILE_PATH):
                if record["order_id"] not in root_ids:
                    root_records.append(record)
                    root_ids.add(record["order_id"])

        existing_count = len(_read_csv(FILE_PATH))
        needs_normalization = (
            not os.path.isfile(FILE_PATH)
            or os.path.getsize(FILE_PATH) == 0
        )
        if not needs_normalization:
            with open(FILE_PATH, "r", newline="", encoding="utf-8-sig") as file:
                needs_normalization = next(csv.reader(file), []) != FIELDNAMES

        if needs_normalization or len(root_records) != existing_count:
            _write_records(root_records)

        _STORE_INITIALIZED = True


def find_medicine(text):
    """Return a supported medicine only when its full name is present."""
    message = str(text).casefold()
    matches = []
    for medicine in MEDICINES:
        escaped = re.escape(medicine).replace(r"\ ", r"[\s-]+")
        if re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", message):
            matches.append(medicine)
    return matches[0] if len(matches) == 1 else None


def suggest_medicine(text):
    """Suggest, but never silently substitute, a close supported name."""
    from difflib import get_close_matches

    words = re.findall(r"[a-z]+", str(text).casefold())
    names = [name for name in MEDICINES if " " not in name]
    matches = {
        candidate
        for word in words
        if len(word) >= 5
        for candidate in get_close_matches(word, names, n=1, cutoff=0.86)
    }
    return next(iter(matches)) if len(matches) == 1 else None


def get_business_hours_status(
    current_time: datetime | None = None,
) -> tuple[bool, str]:
    """Return whether the pharmacy is open and the next-opening message."""
    current = current_time if current_time is not None else datetime.now()
    schedule = _business_hours_for_day(current.weekday())
    current_clock = current.time()
    is_open = any(
        opening <= current_clock < closing
        for opening, closing in schedule
    )
    if is_open:
        return True, ""

    next_opening = next(
        (opening for opening, _ in schedule if current_clock < opening),
        None,
    )
    opening_day = current
    if next_opening is None:
        days_until_open = 1
        opening_day = current + timedelta(days=days_until_open)
        while not _business_hours_for_day(opening_day.weekday()):
            days_until_open += 1
            opening_day = current + timedelta(days=days_until_open)
        next_opening = _business_hours_for_day(opening_day.weekday())[0][0]

    next_open = opening_day.replace(
        hour=next_opening.hour,
        minute=next_opening.minute,
        second=0,
        microsecond=0,
    )
    if opening_day.date() == current.date():
        opening_description = "today"
    else:
        opening_description = next_open.strftime("%A, %B %d")
    opening_time = next_open.strftime("%I:%M %p").lstrip("0")
    return (
        False,
        "The pharmacy is currently closed. "
        f"The next opening time is {opening_description} at {opening_time}.",
    )


def _business_hours_for_day(weekday):
    if weekday == 6:
        return PHARMACY_SUNDAY_HOURS
    if weekday in PHARMACY_OPEN_DAYS:
        return ((PHARMACY_OPEN_TIME, PHARMACY_CLOSE_TIME),)
    return ()


def _format_clock(value):
    return value.strftime("%I:%M %p").lstrip("0")


def _format_intervals(intervals):
    return " and ".join(
        f"{_format_clock(opening)} to {_format_clock(closing)}"
        for opening, closing in intervals
    )


def get_business_hours_reply(question):
    """Describe configured hours, narrowed to a named day when asked."""
    query = str(question).casefold()
    if "sunday" in query:
        intervals = _business_hours_for_day(6)
        return (
            "Our pharmacy is open on Sunday from "
            f"{_format_intervals(intervals)}, and closed from "
            f"{_format_clock(intervals[0][1])} to "
            f"{_format_clock(intervals[1][0])}."
        )

    if any(
        day in query
        for day in (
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
        return (
            "Our pharmacy is open Monday to Saturday, from "
            f"{_format_clock(PHARMACY_OPEN_TIME)} to "
            f"{_format_clock(PHARMACY_CLOSE_TIME)}."
        )

    sunday_intervals = _business_hours_for_day(6)
    weekday_reply = (
        "Our pharmacy is open Monday to Saturday, from "
        f"{_format_clock(PHARMACY_OPEN_TIME)} to "
        f"{_format_clock(PHARMACY_CLOSE_TIME)}."
    )
    sunday_reply = (
        "Our pharmacy is open on Sunday from "
        f"{_format_intervals(sunday_intervals)}, and closed from "
        f"{_format_clock(sunday_intervals[0][1])} to "
        f"{_format_clock(sunday_intervals[1][0])}."
    )
    return f"{weekday_reply} {sunday_reply}"


def get_available_stock(medicine):
    medicine = str(medicine).strip().lower()
    if medicine not in MEDICINES:
        return 0

    with _STORE_LOCK:
        _ensure_order_store()
        committed_quantity = 0
        for record in _read_csv(FILE_PATH):
            if record["medicine"] != medicine:
                continue
            try:
                committed_quantity += int(record["qty"])
            except (TypeError, ValueError):
                log.warning("Ignoring invalid quantity in an existing order row.")
        return max(0, MEDICINES[medicine]["stock"] - committed_quantity)


def check_medicine_availability(medicine):
    medicine = str(medicine).lower().strip()
    if medicine not in MEDICINES:
        return "Medicine not found in our inventory."

    available = get_available_stock(medicine)
    if available <= 0:
        return f"{medicine} is currently out of stock."
    return f"{medicine} is available. Stock: {available}."


def get_medicine_price(medicine):
    medicine = str(medicine).lower().strip()
    if medicine not in MEDICINES:
        return "Medicine not found in our inventory."
    return f"Price of {medicine}: Rs. {MEDICINES[medicine]['price']}"


def calculate_order_total(medicine, qty):
    medicine = str(medicine).lower().strip()
    if medicine not in MEDICINES:
        return "Medicine not found."

    try:
        qty = int(qty)
    except (ValueError, TypeError):
        return "Please enter a valid quantity."
    if qty <= 0:
        return "Please enter a valid quantity."

    available = get_available_stock(medicine)
    if available <= 0:
        return f"{medicine} is currently out of stock."
    if qty > available:
        return f"Insufficient stock. Available: {available}."
    return f"Total amount: Rs. {MEDICINES[medicine]['price'] * qty}"


def save_order(order):
    if not isinstance(order, dict):
        raise TypeError("Order must be a dictionary.")

    required_fields = set(FIELDNAMES) - {"order_id"}
    missing_fields = sorted(required_fields - order.keys())
    if missing_fields:
        raise ValueError(f"Missing order fields: {', '.join(missing_fields)}")

    record = {field: order.get(field, "") for field in FIELDNAMES}
    record["order_id"] = str(record["order_id"] or uuid.uuid4())
    record["name"] = str(record["name"]).strip()
    record["medicine"] = str(record["medicine"]).strip().lower()
    record["order_type"] = str(record["order_type"]).strip().lower()

    if not record["name"]:
        raise ValueError("Customer name is required.")
    if record["medicine"] not in MEDICINES:
        raise ValueError("Order contains an unsupported medicine.")
    try:
        quantity = int(record["qty"])
    except (TypeError, ValueError) as exc:
        raise ValueError("Order quantity must be a positive integer.") from exc
    if quantity <= 0:
        raise ValueError("Order quantity must be a positive integer.")
    record["qty"] = str(quantity)
    if record["order_type"] not in {"pickup", "delivery"}:
        raise ValueError("Order type must be pickup or delivery.")
    _validate_iso_date(record["date"])

    medicine_details = MEDICINES[record["medicine"]]
    expected_total = quantity * medicine_details["price"]
    try:
        total = int(record["total"])
    except (TypeError, ValueError) as exc:
        raise ValueError("Order total must be an integer.") from exc
    if total != expected_total:
        raise ValueError("Order total does not match the inventory price.")
    record["total"] = str(total)

    prescription_required = bool(medicine_details["prescription"])
    if str(record["prescription_required"]).lower() not in {
        str(prescription_required).lower(),
        "1" if prescription_required else "0",
    }:
        raise ValueError("Prescription requirement does not match inventory.")
    record["prescription_required"] = str(prescription_required)
    verified = str(record["prescription_verified"]).strip().lower() in {
        "true",
        "1",
        "yes",
    }
    if prescription_required and not verified:
        raise ValueError("The prescription must be verified before saving.")
    record["prescription_verified"] = str(verified)

    with _STORE_LOCK:
        _ensure_order_store()
        existing_records = _read_csv(FILE_PATH)
        if any(row["order_id"] == record["order_id"] for row in existing_records):
            return False

        committed_quantity = sum(
            int(row["qty"])
            for row in existing_records
            if row["medicine"] == record["medicine"] and row["qty"].isdigit()
        )
        available = max(0, medicine_details["stock"] - committed_quantity)
        if quantity > available:
            raise InsufficientStockError(
                f"Insufficient stock of {record['medicine']}. "
                f"Available quantity: {available}."
            )

        with open(FILE_PATH, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writerow(record)
            file.flush()
            os.fsync(file.fileno())
    return True


def search_faq(question):
    q = str(question).lower().strip()
    if any(word in q for word in ["timing", "opening", "closing", "hours", "open"]):
        return get_business_hours_reply(q)
    if any(
        day in q
        for day in (
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
            "weekday",
            "weekdays",
        )
    ):
        return get_business_hours_reply(q)
    if "holiday" in q:
        return "Please contact Sailesh Medicals to confirm holiday timings."
    if "delivery" in q:
        return (
            "Delivery is available. Please confirm your delivery "
            "location with Sailesh Medicals."
        )
    if "pickup" in q or "pick up" in q:
        return "Medicine pickup is available at Sailesh Medicals."
    if "location" in q or "address" in q:
        return "Please contact Sailesh Medicals for the exact shop address."
    if "prescription" in q:
        return (
            "Prescription medicines require a valid prescription "
            "and pharmacist verification."
        )
    return "Please contact Sailesh Medicals for more information."
