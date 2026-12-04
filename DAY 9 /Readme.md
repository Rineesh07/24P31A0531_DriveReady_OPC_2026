# DAY 9 TASKS

## My Project

I connected my **Sailesh Medicals – Pharmacy Assistant Agentic AI Project** to real-world services. On Day 9, I worked on integrating Telegram, Google Sheets, and Gmail with my existing AI agent team.

The main objective was to make the pharmacy assistant accessible through Telegram, store approved medicine orders in Google Sheets, and send order confirmation details through Gmail.

The project uses the following integrations:

- **Telegram:** Provides an interface for customers to communicate with the AI pharmacy assistant.
- **Google Sheets:** Stores approved medicine order details as records.
- **Gmail:** Sends order confirmation and invoice details to the shop owner.
- **Owner Approval:** Allows the pharmacist or shop owner to approve or decline medicine orders through Telegram buttons.

## My Split

In my business, **Sailesh Medicals**, the AI bot acts as the receptionist, customers communicate with the bot through Telegram, and the pharmacist or shop owner verifies and approves medicine orders.

**Telegram Bot (`bot.py`):** It acts as the front door of my application. Customers can ask about medicine availability, prices, and place orders through Telegram.

**async and await:** These are used to handle multiple customer requests without blocking the entire Telegram bot while the AI agent team processes a request.

**Owner Approval:** It sends medicine order details to the shop owner through Telegram with Approve and Decline buttons. Only the authorized owner can approve or decline orders.

**Google Sheets:** It stores approved medicine order details, such as customer name, medicine name, quantity, order date, order type, and total amount.

**Gmail:** It sends order confirmation and invoice details to the shop owner after the order is processed.

**save_order:** It saves approved medicine order details in Google Sheets instead of storing them only in a CSV file.

**CSV Backup:** If Google Sheets is unavailable, the system stores the order details in the CSV database as a backup.

## Pydantic Model for My Business

In my business, the Pydantic model collects and validates the following customer and medicine order details:

1. Customer name
2. Medicine name
3. Required quantity
4. Order date
5. Order type (Pickup or Delivery)
6. Prescription requirement

The Pydantic model ensures that the customer provides the required information before processing a medicine order.

After collecting the details, the information is passed to the AI agent team. The system checks medicine availability, retrieves the medicine price, calculates the total amount, and requests pharmacist approval.

After approval, the order details are stored in Google Sheets, and an invoice confirmation is sent through Gmail.

## Telegram Integration

I integrated my Sailesh Medicals project with Telegram using the Telegram Bot API.

I created a Telegram bot using **@BotFather** and generated a bot token. The token is stored securely in the `.env` file.

The Telegram bot supports the following operations:

- `/start` – Starts the pharmacy assistant.
- `/myid` – Displays the Telegram chat ID.
- Customer messages – Allows customers to ask questions and place medicine orders.
- Approve / Decline buttons – Allows the shop owner to verify and respond to pending orders.

The `bot.py` file connects Telegram with my existing AI agent team.

## Google Sheets Integration

I integrated Google Sheets to maintain customer medicine order records.

I created a Google Cloud project, enabled the Google Sheets API and Google Drive API, and generated service account credentials.

The service account allows my Python application to access Google Sheets without requiring manual login every time.

After an order is approved, the `save_order` function stores the order details in the Google Sheets database.

The `credentials.json` file and Google Sheet ID are configured securely and are not exposed publicly on GitHub.

## Gmail Integration

I integrated Gmail to send medicine order confirmation and invoice details.

I enabled 2-Step Verification in my Google account and generated a Gmail App Password.

The Gmail configuration is stored securely in the `.env` file.

After an order is approved and saved, the system uses Python's `smtplib` library to send an email containing the order details and total amount to the shop owner.

## Agentic AI Project

I upgraded my **Sailesh Medicals – Pharmacy Assistant Agentic AI Project** by connecting the existing Day 8 AI agent team with real-world services.

The project uses LangChain, LangGraph, Groq, Pydantic, Telegram, Google Sheets, and Gmail.

The AI assistant helps customers check medicine availability, get medicine prices, and place medicine orders.

The pharmacist or shop owner verifies medicine availability and prescription requirements before approving an order.

After approval, the system stores the order details in Google Sheets and sends an invoice confirmation through Gmail.

If Google Sheets fails, the system uses the CSV database as a backup to avoid losing approved order records.

## GitHub Repository

I uploaded my updated Sailesh Medicals project files to my GitHub repository.

The `.env`, `credentials.json`, `.venv`, and `team.log` files are excluded from GitHub using `.gitignore`.

This protects sensitive information, API keys, Google service account credentials, and unnecessary project files from being publicly exposed.
