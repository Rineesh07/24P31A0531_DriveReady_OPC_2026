
# 💊 Sailesh Medicals – AI Pharmacy Assistant

An AI-powered Pharmacy Assistant built using Python and AI Agents to automate customer interactions, check medicine availability, calculate order prices, and manage pharmacy orders efficiently.

---

## 📌 Project Overview

**Sailesh Medicals AI Assistant** is an intelligent pharmacy chatbot designed to simplify pharmacy operations and improve customer service.

Customers can interact with the assistant using natural language to:

- 💊 Check medicine availability.
- 💰 Get medicine prices.
- ❓ Ask pharmacy-related questions.
- 🛒 Place medicine orders.
- 🧮 Calculate the total order amount.
- 📦 Choose pickup or other supported order options.
- ✅ Receive order confirmation.

The system uses multiple AI agents to handle customer inquiries, sales operations, and order processing.

---

## ✨ Key Features

- 🤖 **AI-Powered Chatbot:** Understands and responds to customer messages.
- 💊 **Medicine Availability:** Checks medicine stock from CSV records.
- 💰 **Price Calculation:** Automatically calculates order totals.
- 🛒 **Order Management:** Processes customer medicine orders.
- 📦 **Stock Management:** Tracks available medicine quantities.
- 📄 **CSV Integration:** Stores customer orders in CSV files.
- 🧾 **Order Records:** Maintains order details, including customer name, medicine, quantity, date, order type, and total amount.
- 🔐 **Prescription Verification:** Supports prescription-related order verification.
- 🕒 **Business Hours:** Provides pharmacy opening and closing information.
- 🧠 **Multi-Agent Architecture:** Uses specialized agents for different pharmacy operations.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | AI application development |
| LangGraph | Multi-agent workflow management |
| Groq API | LLM integration |
| CSV | Medicine inventory and order storage |
| Python-dotenv | Environment variable management |
| Git & GitHub | Version control |

---

## 🏗️ Project Architecture

The application follows a multi-agent architecture.

1. **Supervisor Agent:** Understands customer requests and routes them to the appropriate agent.
2. **Marketing Agent:** Handles promotional and marketing-related requests.
3. **Sales & Support Agent:** Handles medicine inquiries, availability, pricing, and customer support.
4. **Operations Agent:** Manages order processing and order storage.
5. **Owner Approval:** Supports approval-based order processing where configured.

---

## 📂 Project Structure

```text
Sailesh-Medicals/
│
├── agents.py
├── team.py
├── tools.py
├── app.py
├── test_email.py
│
├── data/
│   ├── medicines.csv
│   └── orders.csv
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

*The structure may vary depending on your implementation.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Sailesh-Medicals
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Add any other environment variables required by your implementation.

### 7. Run the Application

```bash
python app.py
```

---

## 💬 Example Customer Interaction

### 👤 Customer

```text
Hi, I am Sunny. I want to order 10 paracetamol tablets for pickup today.
Please check availability, calculate the total amount, and process my order.
```

### 🤖 AI Assistant

```text
Paracetamol is available.
Stock: 88

Your order details have been processed.

Total Amount: ₹200
Order Type: Pickup
```

*Example interaction based on the project workflow.*

---

## 📊 Order Management

The application maintains order records in CSV format.

### Example Order Record

| Customer | Medicine | Quantity | Order Type | Total |
|---|---|---:|---|---:|
| Sunny | Paracetamol | 10 | Pickup | ₹200 |

Order records can include:

- Customer name
- Medicine name
- Quantity
- Order date
- Order type
- Total amount
- Prescription requirement
- Prescription verification status

---

## 🔒 Security

- 🔑 API keys are stored in environment variables.
- 🚫 Sensitive credentials should not be committed to GitHub.
- 🔐 `.env` should be included in `.gitignore`.
- 🛡️ Customer and order records should be handled securely.

---

## 🚀 Future Enhancements

- 📱 Telegram chatbot integration.
- 📊 Google Sheets integration.
- 📧 Gmail invoice generation.
- 💳 Online payment integration.
- 📦 Real-time inventory updates.
- 📅 Medicine expiry-date tracking.
- 🧾 Improved prescription verification.
- 🌐 Web-based pharmacy dashboard.

---

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Python programming.
- AI Agent development.
- Multi-agent workflow orchestration.
- LangGraph implementation.
- LLM integration using Groq.
- CSV file handling.
- Environment variable management.
- Git and GitHub.

---

## 👨‍💻 Developer

**Sunny Rineesh**

🎓 AI Agents Workshop – Level 4 Capstone Project

🔗 **GitHub:** [Rineesh07](https://github.com/Rineesh07)

---

⭐ If you find this project interesting, feel free to explore the repository!

**© 2026 Sailesh Medicals – AI Pharmacy Assistant**
