
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sailesh Medicals - AI Multi-Agent Pharmacy Assistant</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.7;
            margin: 0;
            padding: 30px;
            background: #f4f7fb;
            color: #263238;
        }

        .container {
            max-width: 1050px;
            margin: auto;
            background: white;
            padding: 35px;
            border-radius: 12px;
            box-shadow: 0 3px 15px rgba(0,0,0,0.08);
        }

        header {
            text-align: center;
            background: #087f8c;
            color: white;
            padding: 35px;
            border-radius: 10px;
        }

        header h1 {
            margin-bottom: 10px;
        }

        h2 {
            color: #087f8c;
            border-bottom: 2px solid #dce8ed;
            padding-bottom: 8px;
            margin-top: 35px;
        }

        h3 {
            color: #15616d;
        }

        .card {
            background: #f1f8fa;
            border-left: 5px solid #087f8c;
            padding: 15px;
            margin: 15px 0;
            border-radius: 6px;
        }

        .highlight {
            background: #e8f5e9;
            padding: 15px;
            border-radius: 6px;
        }

        code {
            background: #e8edf2;
            padding: 3px 6px;
            border-radius: 4px;
        }

        pre {
            background: #263238;
            color: #ffffff;
            padding: 18px;
            border-radius: 8px;
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 18px 0;
        }

        th, td {
            border: 1px solid #d5dfe5;
            padding: 12px;
            text-align: left;
        }

        th {
            background: #087f8c;
            color: white;
        }

        tr:nth-child(even) {
            background: #f1f6f8;
        }

        .tag {
            display: inline-block;
            background: #d9f0f2;
            color: #07545c;
            padding: 5px 12px;
            margin: 4px;
            border-radius: 15px;
            font-size: 13px;
        }

        footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            background: #087f8c;
            color: white;
            border-radius: 8px;
        }

        a {
            color: #087f8c;
        }
    </style>
</head>

<body>

<div class="container">

<header>
    <h1>🏥 Sailesh Medicals</h1>
    <h2 style="color:white; border:none;">
        AI-Powered Multi-Agent Pharmacy Assistant
    </h2>
    <p>
        Intelligent Pharmacy Management Using LangGraph,
        LangChain and Python
    </p>
    <span class="tag">Python</span>
    <span class="tag">LangGraph</span>
    <span class="tag">LangChain</span>
    <span class="tag">Groq LLM</span>
    <span class="tag">ChromaDB</span>
</header>

<section>
    <h2>📌 Project Overview</h2>

    <p>
        Sailesh Medicals AI Multi-Agent Pharmacy Assistant is an
        intelligent pharmacy management system developed using
        Python, LangChain and LangGraph.
    </p>

    <p>
        The system uses multiple specialized AI agents to handle
        customer queries, medicine availability, medicine prices,
        order processing, prescription verification and pharmacy
        marketing activities.
    </p>

    <p>
        A supervisor agent coordinates all the agents and decides
        which agent should execute the next task.
    </p>

    <div class="highlight">
        <strong>Project Goal:</strong>
        Automate pharmacy customer support and order management
        while maintaining pharmacist approval for orders that
        require verification.
    </div>
</section>

<section>
    <h2>🎯 Key Features</h2>

    <ul>
        <li>AI-powered customer support.</li>
        <li>Medicine availability checking.</li>
        <li>Medicine price retrieval.</li>
        <li>Automatic order total calculation.</li>
        <li>Medicine inventory verification.</li>
        <li>Prescription requirement checking.</li>
        <li>Pharmacist approval using LangGraph interrupts.</li>
        <li>Pickup and delivery order support.</li>
        <li>Automatic invoice generation.</li>
        <li>Customer and order information storage using CSV.</li>
        <li>FAQ search using ChromaDB.</li>
        <li>Marketing content generation.</li>
        <li>Supervisor-based multi-agent coordination.</li>
        <li>Logging and error handling.</li>
    </ul>
</section>

<section>
    <h2>🤖 AI Agent Architecture</h2>

    <div class="card">
        <h3>1. Sales Agent</h3>
        <p><strong>Job:</strong> Handle customer queries and medicine orders.</p>
        <p><strong>Tools:</strong></p>
        <ul>
            <li>check_medicine_availability</li>
            <li>get_medicine_price</li>
            <li>calculate_order_total</li>
            <li>search_faq</li>
        </ul>
        <p><strong>Reads:</strong> Customer message, medicine inventory and FAQs.</p>
        <p><strong>Writes:</strong> Customer reply and order details.</p>
        <p><strong>Never:</strong> Guess medicine prices, availability or prescription requirements.</p>
    </div>

    <div class="card">
        <h3>2. Marketing Agent</h3>
        <p><strong>Job:</strong> Generate pharmacy marketing content.</p>
        <p><strong>Tools:</strong> LLM.</p>
        <p><strong>Reads:</strong> Owner's marketing request.</p>
        <p><strong>Writes:</strong> Promotional post drafts.</p>
        <p><strong>Never:</strong> Invent medicine discounts or unsupported medical claims.</p>
    </div>

    <div class="card">
        <h3>3. Operations Agent</h3>
        <p><strong>Job:</strong> Process pharmacist-approved orders.</p>
        <p><strong>Tools:</strong> Inventory verification and save_order.</p>
        <p><strong>Reads:</strong> Approved order, stock and prescription verification status.</p>
        <p><strong>Writes:</strong> orders.csv and invoice.</p>
        <p><strong>Never:</strong> Process an order without the required pharmacist verification.</p>
    </div>

    <div class="card">
        <h3>4. Pharmacist Approval</h3>
        <p><strong>Job:</strong> Review and approve or reject orders.</p>
        <p><strong>Technology:</strong> LangGraph interrupt().</p>
        <p><strong>Reads:</strong> Order details, stock status and prescription status.</p>
        <p><strong>Writes:</strong> Approval decision and verification status.</p>
        <p><strong>Never:</strong> Automatically approve an order that requires human verification.</p>
    </div>

    <div class="card">
        <h3>5. Decline Agent</h3>
        <p><strong>Job:</strong> Handle rejected orders.</p>
        <p><strong>Reads:</strong> Pharmacist's rejection decision.</p>
        <p><strong>Writes:</strong> Rejection message to the customer.</p>
        <p><strong>Never:</strong> Save a rejected order as a confirmed order.</p>
    </div>

    <div class="card">
        <h3>6. Supervisor Agent</h3>
        <p><strong>Job:</strong> Coordinate all agents.</p>
        <p><strong>Technology:</strong> LangGraph StateGraph and structured output.</p>
        <p><strong>Reads:</strong> Customer message, order status and completed agents.</p>
        <p><strong>Writes:</strong> Next agent selection.</p>
        <p><strong>Never:</strong> Route an order around pharmacist approval.</p>
    </div>
</section>

<section>
    <h2>🔄 Multi-Agent Workflow</h2>

    <pre>
                 START
                   |
                   v
             SUPERVISOR
                   |
          +--------+---------+
          |                  |
          v                  v
      CUSTOMER             OWNER
          |                  |
          v                  v
       SALES              MARKETING
          |                  |
          v                  v
     ORDER COMPLETE       DRAFT POST
          |
          v
   PHARMACIST APPROVAL
          |
       +--+--+
       |     |
      YES    NO
       |     |
       v     v
  OPERATIONS DECLINE
       |     |
       v     v
  SAVE CSV  REJECTION
       |
       v
    INVOICE
       |
       v
     FINISH
    </pre>

    <p>
        The supervisor routes each request to the appropriate agent.
        Orders requiring approval are paused until the pharmacist
        provides a decision.
    </p>
</section>

<section>
    <h2>📋 State Contract</h2>

    <p>
        TeamState is the shared communication structure used by
        LangGraph agents.
    </p>

    <table>
        <tr>
            <th>State Key</th>
            <th>Writer</th>
            <th>Reader</th>
        </tr>
        <tr>
            <td>message</td>
            <td>Application</td>
            <td>Supervisor, Sales, Marketing</td>
        </tr>
        <tr>
            <td>reply</td>
            <td>Sales, Operations, Decline, Marketing</td>
            <td>Application</td>
        </tr>
        <tr>
            <td>order</td>
            <td>Sales</td>
            <td>Supervisor, Pharmacist, Operations</td>
        </tr>
        <tr>
            <td>approved</td>
            <td>Pharmacist Approval</td>
            <td>Supervisor, Operations/Decline</td>
        </tr>
        <tr>
            <td>invoice</td>
            <td>Operations</td>
            <td>Application</td>
        </tr>
        <tr>
            <td>post</td>
            <td>Marketing</td>
            <td>Application</td>
        </tr>
        <tr>
            <td>done</td>
            <td>Completed Agents</td>
            <td>Supervisor</td>
        </tr>
        <tr>
            <td>next</td>
            <td>Supervisor</td>
            <td>Graph Router</td>
        </tr>
    </table>
</section>

<section>
    <h2>💊 Medicine Inventory</h2>

    <p>The pharmacy inventory includes the following medicines:</p>

    <ul>
        <li>Paracetamol</li>
        <li>Cetirizine</li>
        <li>Vitamin C</li>
        <li>Antacid</li>
        <li>Amoxicillin</li>
        <li>Omeprazole</li>
    </ul>

    <p>
        Medicine prices, stock quantities and prescription
        requirements are maintained in the medicine inventory
        configuration.
    </p>

    <p>
        Prescription-required medicines must undergo the
        appropriate pharmacist verification before order
        processing.
    </p>
</section>

<section>
    <h2>📂 Project Structure</h2>

    <pre>
Sailesh-Medicals/
│
├── app.py
├── agents.py
├── team.py
├── tools.py
├── graph.py
├── requirements.txt
├── .env
├── team.log
│
└── data/
    ├── orders.csv
    ├── customers.csv
    └── chroma/
    </pre>

    <p>
        <strong>Note:</strong> The exact files may vary depending
        on the latest project version. Keep only the modules
        actually used by your application.
    </p>

    <table>
        <tr>
            <th>File</th>
            <th>Purpose</th>
        </tr>
        <tr>
            <td>app.py</td>
            <td>Application entry point and customer interaction.</td>
        </tr>
        <tr>
            <td>agents.py</td>
            <td>Defines specialized AI agents and approval functions.</td>
        </tr>
        <tr>
            <td>team.py</td>
            <td>Defines shared state, supervisor and LangGraph workflow.</td>
        </tr>
        <tr>
            <td>tools.py</td>
            <td>Medicine tools, FAQ search and CSV storage.</td>
        </tr>
        <tr>
            <td>requirements.txt</td>
            <td>Python project dependencies.</td>
        </tr>
        <tr>
            <td>.env</td>
            <td>Stores API credentials securely.</td>
        </tr>
        <tr>
            <td>team.log</td>
            <td>Records agent activities and supervisor decisions.</td>
        </tr>
        <tr>
            <td>data/orders.csv</td>
            <td>Stores confirmed pharmacy orders.</td>
        </tr>
        <tr>
            <td>data/customers.csv</td>
            <td>Stores customer information.</td>
        </tr>
        <tr>
            <td>data/chroma/</td>
            <td>Persistent FAQ vector database.</td>
        </tr>
    </table>
</section>

<section>
    <h2>🧾 Order Data Structure</h2>

    <p>Each order contains the following information:</p>

    <pre>
name
medicine
qty
date
order_type
total
prescription_required
prescription_verified
    </pre>

    <p>
        The order type supports pickup and delivery.
        Confirmed orders are stored in orders.csv.
    </p>
</section>

<section>
    <h2>🛠️ Technologies Used</h2>

    <table>
        <tr>
            <th>Technology</th>
            <th>Purpose</th>
        </tr>
        <tr>
            <td>Python</td>
            <td>Core programming language.</td>
        </tr>
        <tr>
            <td>LangChain</td>
            <td>AI agent creation and tool integration.</td>
        </tr>
        <tr>
            <td>LangGraph</td>
            <td>Multi-agent orchestration and workflow management.</td>
        </tr>
        <tr>
            <td>Groq LLM</td>
            <td>Language model inference.</td>
        </tr>
        <tr>
            <td>ChromaDB</td>
            <td>FAQ vector storage and retrieval.</td>
        </tr>
        <tr>
            <td>Pydantic</td>
            <td>Structured data validation.</td>
        </tr>
        <tr>
            <td>Pandas / CSV</td>
            <td>Data storage and processing where used.</td>
        </tr>
    </table>
</section>

<section>
    <h2>⚙️ Installation and Setup</h2>

    <h3>Step 1: Clone the repository</h3>

    <pre>
git clone YOUR_GITHUB_REPOSITORY_URL
cd Sailesh-Medicals
    </pre>

    <h3>Step 2: Create a virtual environment</h3>

    <pre>
python -m venv venv
    </pre>

    <h3>Step 3: Activate the environment</h3>

    <pre>
venv\Scripts\activate
    </pre>

    <h3>Step 4: Install dependencies</h3>

    <pre>
pip install -r requirements.txt
    </pre>

    <h3>Step 5: Configure environment variables</h3>

    <p>
        Add your required API credentials to the .env file.
        Never upload API keys to GitHub.
    </p>

    <h3>Step 6: Run the application</h3>

    <pre>
python app.py
    </pre>
</section>

<section>
    <h2>🧪 Project Testing</h2>

    <table>
        <tr>
            <th>Test</th>
            <th>Input</th>
            <th>Expected Result</th>
        </tr>
        <tr>
            <td>1. Medicine Query</td>
            <td>Do you have paracetamol?</td>
            <td>Sales agent checks availability.</td>
        </tr>
        <tr>
            <td>2. Price Query</td>
            <td>What is the price of paracetamol?</td>
            <td>Sales agent returns the configured price.</td>
        </tr>
        <tr>
            <td>3. Customer Order</td>
            <td>Customer provides medicine and quantity.</td>
            <td>Sales collects order details.</td>
        </tr>
        <tr>
            <td>4. Approval</td>
            <td>Pharmacist approves the order.</td>
            <td>Operations processes the order.</td>
        </tr>
        <tr>
            <td>5. Rejection</td>
            <td>Pharmacist rejects the order.</td>
            <td>Decline agent sends a rejection message.</td>
        </tr>
        <tr>
            <td>6. Marketing</td>
            <td>Owner requests a pharmacy post.</td>
            <td>Marketing generates a draft.</td>
        </tr>
        <tr>
            <td>7. Invoice</td>
            <td>Approved order.</td>
            <td>Invoice is generated and order is saved.</td>
        </tr>
        <tr>
            <td>8. Logging</td>
            <td>Execute different workflows.</td>
            <td>Agent activity is recorded in team.log.</td>
        </tr>
    </table>
</section>

<section>
    <h2>🔐 Security and Reliability</h2>

    <ul>
        <li>API keys are maintained in environment variables.</li>
        <li>Human approval is required for applicable prescription orders.</li>
        <li>Stock is rechecked before order processing.</li>
        <li>Rejected orders are not saved as confirmed orders.</li>
        <li>Graph recursion limits prevent uncontrolled execution.</li>
        <li>Logging helps identify workflow errors.</li>
        <li>Customer information should be handled securely.</li>
    </ul>
</section>

<section>
    <h2>🚀 Future Enhancements</h2>

    <ul>
        <li>Telegram-based pharmacy chatbot.</li>
        <li>Gmail integration for order notifications.</li>
        <li>Live medicine inventory database.</li>
        <li>Automated order status updates.</li>
        <li>Pharmacist dashboard.</li>
        <li>Customer order history.</li>
        <li>Web-based pharmacy management dashboard.</li>
    </ul>
</section>

<section>
    <h2>📚 Key Concepts Learned</h2>

    <table>
        <tr>
            <th>Concept</th>
            <th>Application</th>
        </tr>
        <tr>
            <td>Multi-Agent Architecture</td>
            <td>Different agents perform specialized tasks.</td>
        </tr>
        <tr>
            <td>Supervisor Pattern</td>
            <td>Controls agent execution.</td>
        </tr>
        <tr>
            <td>StateGraph</td>
            <td>Defines the workflow.</td>
        </tr>
        <tr>
            <td>Human-in-the-Loop</td>
            <td>Pharmacist approval.</td>
        </tr>
        <tr>
            <td>Structured Output</td>
            <td>Validates order information.</td>
        </tr>
        <tr>
            <td>RAG / Vector Search</td>
            <td>Retrieves pharmacy FAQs.</td>
        </tr>
        <tr>
            <td>Logging</td>
            <td>Tracks agent execution.</td>
        </tr>
    </table>
</section>

<footer>
    <h2 style="color:white; border:none;">
        🏥 Sailesh Medicals
    </h2>
    <p>AI-Powered Multi-Agent Pharmacy Assistant</p>
    <p>Built with Python, LangChain and LangGraph.</p>
    <p>© 2026 Sailesh Medicals. All Rights Reserved.</p>
</footer>

</div>

</body>
</html>

