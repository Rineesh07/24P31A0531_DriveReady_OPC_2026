
<h1>DAY 7 TASKS</h1>

<h2>My Project</h2>

<p>I pushed my Sailesh Medicals project files into the GitHub repository. After uploading the project, I checked the repository and noticed that the .gitignore, .venv, and .env files were not added to GitHub.</p>

<p>The .gitignore file contains instructions to exclude unnecessary files and folders, such as .venv and .env, from the repository.</p>

<p>The .venv folder contains the project's Python virtual environment and installed packages. The .env file contains sensitive information such as the Groq API key and other environment variables.</p>

<p>These files are excluded from GitHub to protect confidential information and avoid uploading unnecessary project files.</p>

<h2>My Split</h2>

<p>In my business, <strong>Sailesh Medicals</strong>, the receptionist is an AI bot, and customers are the people who visit or contact the medical shop.</p>

<p><strong>check_medicine_availability:</strong> It is responsible for checking whether a particular medicine is available in the shop.</p>

<p><strong>get_medicine_price:</strong> It is responsible for providing the price of medicines.</p>

<p><strong>calculate_order_total:</strong> It calculates the total cost based on the medicine quantity.</p>

<p><strong>save_order:</strong> It stores the approved medicine order details in the CSV database.</p>

<p><strong>owner_approval:</strong> It allows the pharmacist or shop owner to verify medicine availability and prescription requirements before confirming an order.</p>

<h2>Pydantic Model for My Business</h2>

<p>In my business, the Pydantic model consists of the following details:</p>

<ol>
    <li>Customer name</li>
    <li>Medicine name</li>
    <li>Required quantity</li>
    <li>Order date</li>
    <li>Order type (Pickup or Delivery)</li>
    <li>Prescription requirement</li>
</ol>

<p>The Pydantic model is responsible for collecting and validating the required information from customers to place medicine orders.</p>

<p>In the backend, the collected details are sent to the medicine-ordering functions, where the system checks medicine information, calculates the total price, and requests pharmacist approval.</p>

<p>After verification and approval, the save_order function stores the customer's order details in the CSV database.</p>

<h2>Agentic AI Project</h2>

<p>I have uploaded my <strong>Sailesh Medicals – Pharmacy Assistant Agentic AI Project</strong> folder into my GitHub repository.</p>

<p>The project uses LangChain, LangGraph, Groq, and Pydantic to create an AI-powered pharmacy assistant.</p>

<p>The AI assistant helps customers check medicine availability, get medicine prices, and place medicine orders. The pharmacist verifies orders and prescription requirements before confirmation.</p>


