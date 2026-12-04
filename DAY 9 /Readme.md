
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sailesh Medicals - AI Pharmacy Assistant</title>
</head>
<body>

    <h1>💊 Sailesh Medicals – AI Pharmacy Assistant</h1>

    <p>
        An AI-powered Pharmacy Assistant built using Python and AI Agents
        to automate customer interactions, check medicine availability,
        calculate order prices, and manage pharmacy orders efficiently.
    </p>

    <hr>

    <h2>📌 Project Overview</h2>

    <p>
        <strong>Sailesh Medicals AI Assistant</strong> is an intelligent
        pharmacy chatbot designed to simplify pharmacy operations and
        improve customer service.
    </p>

    <p>Customers can interact with the assistant using natural language to:</p>

    <ul>
        <li>Check medicine availability.</li>
        <li>Get medicine prices.</li>
        <li>Ask pharmacy-related questions.</li>
        <li>Place medicine orders.</li>
        <li>Calculate the total order amount.</li>
        <li>Choose pickup or other supported order options.</li>
        <li>Receive order confirmation.</li>
    </ul>

    <p>
        The system uses multiple AI agents to handle customer inquiries,
        sales operations, and order processing.
    </p>

    <hr>

    <h2>✨ Key Features</h2>

    <ul>
        <li>🤖 <strong>AI-Powered Chatbot:</strong> Understands and responds to customer messages.</li>
        <li>💊 <strong>Medicine Availability:</strong> Checks medicine stock from CSV records.</li>
        <li>💰 <strong>Price Calculation:</strong> Automatically calculates order totals.</li>
        <li>🛒 <strong>Order Management:</strong> Processes customer medicine orders.</li>
        <li>📦 <strong>Stock Management:</strong> Tracks available medicine quantities.</li>
        <li>📄 <strong>CSV Integration:</strong> Stores customer orders in CSV files.</li>
        <li>🧾 <strong>Order Records:</strong> Maintains order details, including customer name, medicine, quantity, date, order type, and total amount.</li>
        <li>🔐 <strong>Prescription Verification:</strong> Supports prescription-related order verification.</li>
        <li>🕒 <strong>Business Hours:</strong> Provides pharmacy opening and closing information.</li>
        <li>🧠 <strong>Multi-Agent Architecture:</strong> Uses specialized agents for different pharmacy operations.</li>
    </ul>

    <hr>

    <h2>🛠️ Technologies Used</h2>

    <table border="1" cellpadding="8" cellspacing="0">
        <thead>
            <tr>
                <th>Technology</th>
                <th>Purpose</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Python</td>
                <td>Core programming language</td>
            </tr>
            <tr>
                <td>LangChain</td>
                <td>AI application development</td>
            </tr>
            <tr>
                <td>LangGraph</td>
                <td>Multi-agent workflow management</td>
            </tr>
            <tr>
                <td>Groq API</td>
                <td>LLM integration</td>
            </tr>
            <tr>
                <td>CSV</td>
                <td>Medicine inventory and order storage</td>
            </tr>
            <tr>
                <td>Python-dotenv</td>
                <td>Environment variable management</td>
            </tr>
            <tr>
                <td>Git &amp; GitHub</td>
                <td>Version control</td>
            </tr>
        </tbody>
    </table>

    <hr>

    <h2>🏗️ Project Architecture</h2>

    <p>The application follows a multi-agent architecture.</p>

    <ol>
        <li><strong>Supervisor Agent:</strong> Understands customer requests and routes them to the appropriate agent.</li>
        <li><strong>Marketing Agent:</strong> Handles promotional and marketing-related requests.</li>
        <li><strong>Sales &amp; Support Agent:</strong> Handles medicine inquiries, availability, pricing, and customer support.</li>
        <li><strong>Operations Agent:</strong> Manages order processing and order storage.</li>
        <li><strong>Owner Approval:</strong> Supports approval-based order processing where configured.</li>
    </ol>

    <hr>

    <h2>📂 Project Structure</h2>

    <pre>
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
    </pre>

    <p><em>The structure may vary depending on your implementation.</em></p>

    <hr>

    <h2>⚙️ Installation and Setup</h2>

    <h3>1. Clone the Repository</h3>

    <pre><code>git clone YOUR_GITHUB_REPOSITORY_URL</code></pre>

    <h3>2. Navigate to the Project Folder</h3>

    <pre><code>cd Sailesh-Medicals</code></pre>

    <h3>3. Create a Virtual Environment</h3>

    <pre><code>python -m venv .venv</code></pre>

    <h3>4. Activate the Virtual Environment</h3>

    <p><strong>Windows:</strong></p>

    <pre><code>.venv\Scripts\activate</code></pre>

    <h3>5. Install Dependencies</h3>

    <pre><code>pip install -r requirements.txt</code></pre>

    <h3>6. Configure Environment Variables</h3>

    <p>Create a <code>.env</code> file in the project directory.</p>

    <pre><code>GROQ_API_KEY=your_groq_api_key</code></pre>

    <p>Add any other environment variables required by your implementation.</p>

    <h3>7. Run the Application</h3>

    <pre><code>python app.py</code></pre>

    <hr>

    <h2>💬 Example Customer Interaction</h2>

    <h3>Customer:</h3>

    <pre><code>Hi, I am Sunny. I want to order 10 paracetamol tablets for pickup today.
Please check availability, calculate the total amount, and process my order.</code></pre>

    <h3>AI Assistant:</h3>

    <pre><code>Paracetamol is available.
Stock: 88

Your order details have been processed.
Total Amount: ₹200
Order Type: Pickup</code></pre>

    <p><em>Example interaction based on the project workflow.</em></p>

    <hr>

    <h2>📊 Order Management</h2>

    <p>The application maintains order records in CSV format.</p>

    <table border="1" cellpadding="8" cellspacing="0">
        <thead>
            <tr>
                <th>Customer</th>
                <th>Medicine</th>
                <th>Quantity</th>
                <th>Order Type</th>
                <th>Total</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Sunny</td>
                <td>Paracetamol</td>
                <td>10</td>
                <td>Pickup</td>
                <td>₹200</td>
            </tr>
        </tbody>
    </table>

    <p>Order records can include:</p>

    <ul>
        <li>Customer name</li>
        <li>Medicine name</li>
        <li>Quantity</li>
        <li>Order date</li>
        <li>Order type</li>
        <li>Total amount</li>
        <li>Prescription requirement</li>
        <li>Prescription verification status</li>
    </ul>

    <hr>

    <h2>🔒 Security</h2>

    <ul>
        <li>API keys are stored in environment variables.</li>
        <li>Sensitive credentials should not be committed to GitHub.</li>
        <li><code>.env</code> should be included in <code>.gitignore</code>.</li>
        <li>Customer and order records should be handled securely.</li>
    </ul>

    <hr>

    <h2>🚀 Future Enhancements</h2>

    <ul>
        <li>Telegram chatbot integration.</li>
        <li>Google Sheets integration.</li>
        <li>Gmail invoice generation.</li>
        <li>Online payment integration.</li>
        <li>Real-time inventory updates.</li>
        <li>Medicine expiry-date tracking.</li>
        <li>Improved prescription verification.</li>
        <li>Web-based pharmacy dashboard.</li>
    </ul>

    <hr>

    <h2>🎯 Learning Outcomes</h2>

    <p>Through this project, I gained practical experience in:</p>

    <ul>
        <li>Python programming.</li>
        <li>AI Agent development.</li>
        <li>Multi-agent workflow orchestration.</li>
        <li>LangGraph implementation.</li>
        <li>LLM integration using Groq.</li>
        <li>CSV file handling.</li>
        <li>Environment variable management.</li>
        <li>Git and GitHub.</li>
    </ul>

    <hr>

    <h2>👨‍💻 Developer</h2>

    <p><strong>Sunny Rineesh</strong></p>

    <p>AI Agents Workshop – Level 4 Capstone Project</p>

    <p>
        GitHub:
        <a href="https://github.com/Rineesh07" target="_blank">
            Rineesh07
        </a>
    </p>

    <hr>

    <p>⭐ If you find this project interesting, feel free to explore the repository!</p>

</body>
</html>
