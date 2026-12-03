import logging
import os
import uuid

from langgraph.errors import GraphRecursionError
from langgraph.types import Command

from team import graph
from tools import BASE_DIR, get_llm

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(BASE_DIR, "team.log")),
        logging.StreamHandler(),
    ],
)


def main():
    try:
        get_llm()
    except RuntimeError as exc:
        print(f"Configuration error: {exc}")
        return

    print("Welcome to Sailesh Medicals - Pharmacy Assistant!")
    print(
        "Ask about medicine availability, prices, or pharmacy information."
    )
    print("Type 'quit' to stop.")

    while True:
        message = input("\nCustomer: ").strip()
        if message.casefold() == "quit":
            print("Thank you for contacting Sailesh Medicals!")
            return
        if not message:
            print("Please enter a message.")
            continue

        config = {
            "configurable": {"thread_id": str(uuid.uuid4())},
            "recursion_limit": 20,
        }
        try:
            result = graph.invoke(
                {"message": message, "done": []},
                config,
            )

            if "__interrupt__" in result:
                order = result.get("order")
                if not order:
                    print(
                        "The pending order could not be loaded. "
                        "Please contact the pharmacist."
                    )
                    continue

                print("\nPHARMACIST APPROVAL REQUIRED")
                print("--------------------------------")
                print(f"Customer Name: {order['name']}")
                print(f"Medicine: {order['medicine']}")
                print(f"Quantity: {order['qty']}")
                print(f"Order Date: {order['date']}")
                print(f"Order Type: {order['order_type']}")
                print(
                    "Prescription Required: "
                    f"{order['prescription_required']}"
                )
                print(f"Total Amount: Rs. {order['total']}")
                print("--------------------------------")

                answer = input(
                    "Has the pharmacist approved this order? "
                    "Enter yes / no: "
                ).strip().lower()
                result = graph.invoke(Command(resume=answer), config)

            print(
                "\nSailesh Medicals Bot:",
                result.get("reply", "No response generated."),
            )
        except GraphRecursionError:
            print(
                "Bot: Sorry, that took longer than expected. "
                "Please contact the pharmacist."
            )
        except Exception:
            logging.getLogger("team").exception("Request processing failed")
            print("Bot: Sorry, something went wrong. Please try again.")


if __name__ == "__main__":
    main()
