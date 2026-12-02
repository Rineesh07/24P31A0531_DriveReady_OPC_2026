# import os
# from dotenv import load_dotenv

# load_dotenv()
# if os.getenv("GROQ_API_KEY"):
#     print("Groq key loaded.")
# else:
#     print("Groq key is missing.")



import uuid
from langgraph.types import Command
from graph import graph

while True:
    msg = input("\nCustomer (or 'quit'): ").strip()

    if msg.lower() == "quit":
        break

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        }
    }

    try:
        result = graph.invoke(
            {"message": msg},
            config
        )

        if "__interrupt__" in result:

            order = result["__interrupt__"][0].value["order"]

            print(
                "\nPHARMACIST APPROVAL REQUIRED"
            )

            print(
                f"Customer: {order['name']}\n"
                f"Medicine: {order['medicine']}\n"
                f"Quantity: {order['qty']}\n"
                f"Order Date: {order['date']}\n"
                f"Order Type: {order['order_type']}\n"
                f"Prescription Required: "
                f"{order['prescription_required']}\n"
                f"Total Amount: Rs. {order['total']}"
            )

            answer = input(
                "\nApprove after verifying stock and prescription? (yes/no): "
            ).strip().lower()

            result = graph.invoke(
                Command(resume=answer),
                config
            )

        print("\nSailesh Medicals Bot:", result["reply"])

    except Exception as e:

        print(
            "\nBot: Sorry, I couldn't process your medicine order."
        )

        print(
            "Please provide customer name, medicine name, "
            "quantity, and order date."
        )

        print("Error:", e)
