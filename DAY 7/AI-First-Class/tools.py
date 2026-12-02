
import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_retries=3
)

# Sample Pharmacy Inventory
MEDICINES = {
    "paracetamol": {"price": 20, "stock": 100, "prescription": False},
    "cetirizine": {"price": 15, "stock": 50, "prescription": False},
    "vitamin c": {"price": 30, "stock": 75, "prescription": False},
    "antacid": {"price": 25, "stock": 40, "prescription": False},
    "amoxicillin": {"price": 60, "stock": 20, "prescription": True},
    "omeprazole": {"price": 45, "stock": 30, "prescription": True}
}

def check_medicine_availability(medicine: str) -> str:
    """Check whether a medicine is listed and in stock."""

    medicine = medicine.lower().strip()

    if medicine not in MEDICINES:
        return f"{medicine} is not listed in our inventory. Please contact the pharmacist."

    details = MEDICINES[medicine]

    if details["stock"] <= 0:
        return f"{medicine} is currently out of stock."

    return f"{medicine} is available. Stock: {details['stock']}."

def get_medicine_price(medicine: str) -> str:
    """Get the listed price of a medicine."""

    medicine = medicine.lower().strip()

    if medicine not in MEDICINES:
        return "Medicine not found in inventory."

    return f"Price of {medicine}: Rs. {MEDICINES[medicine]['price']}"

def calculate_order_total(medicine: str, qty: int) -> str:
    """Calculate the total medicine order price."""

    medicine = medicine.lower().strip()

    if medicine not in MEDICINES:
        return "Medicine not found."

    if not isinstance(qty, int) or qty <= 0:
        return "Please enter a valid quantity."

    details = MEDICINES[medicine]

    if details["prescription"]:
        return "This medicine requires pharmacist verification of a valid prescription before sale."

    if qty > details["stock"]:
        return f"Insufficient stock. Available quantity: {details['stock']}."

    total = details["price"] * qty

    return f"Medicine: {medicine}\nQuantity: {qty}\nTotal: Rs. {total}"


def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Save an approved medicine order."""

    os.makedirs("data", exist_ok=True)

    fieldnames = [
        "name",
        "medicine",
        "qty",
        "date",
        "order_type",
        "total",
        "prescription_required"
    ]

    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames
        )

        if is_new:
            writer.writeheader()

        writer.writerow(order)

def save_customer_details(
    name: str,
    phone: str,
    path: str = "data/customers.csv"
) -> None:
    """Save customer contact details."""

    os.makedirs("data", exist_ok=True)

    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["name", "phone"]
        )

        if is_new:
            writer.writeheader()

        writer.writerow({
            "name": name,
            "phone": phone
        })