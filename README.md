<<<<<<< HEAD
Orbit – Employee Management System

Orbit is a web-based Employee Management System developed as a Data Structures and Algorithms (DSA) practical project. It provides an HR-style platform for managing employee records, viewing organizational relationships, handling onboarding, and exploring payroll and training operations.

The project demonstrates how different data structures and algorithms can be implemented in a real-world web application. Employee information is stored in a MySQL database and processed using custom-built data structures and algorithms.

Features

1. Authentication and User Management

* User registration and login using email and password.
* Secure password hashing using Werkzeug.
* Token-based authentication.
* Employee and Admin roles.
* Admin-only access to restricted operations.
* User management and password reset.
* Audit log for tracking activities.

2. Employee Management

* View employee records and details.
* Add new employees.
* Update employee information.
* Delete employee records.
* Search employees by name using Linear Search.
* Find employees by ID using Binary Search.
* Sort employee records using Merge Sort and Quick Sort.

3. Organization Chart

* Displays manager-to-employee relationships.
* Represents organizational hierarchy using Graphs.
* Supports Breadth-First Search (BFS).
* Supports Depth-First Search (DFS).

4. Hiring and Onboarding

* Manages the employee onboarding process using a Queue.
* Processes candidates in First In, First Out (FIFO) order.
* Maintains operation history using a Stack.
* Supports undoing the latest supported operation.

5. Payroll and Training

* Evaluates arithmetic bonus expressions using Stack-based Postfix Evaluation.
* Optimizes employee training selections using the 0/1 Knapsack Algorithm.
* Uses Dynamic Programming to select training options within a fixed budget.

6. Dashboard

* Displays workforce statistics.
* Provides employee-related summaries.
* Shows recent application activities.

Technologies Used

Component	Technology
Frontend	HTML, CSS, JavaScript
Backend	Python, Flask
Database	MySQL
Database Connector	mysql-connector-python
Authentication	Werkzeug
API	REST API
Data Structures	Linked List, Stack, Queue, Tree, Graph
Algorithms	Searching, Sorting, BFS, DFS, Dynamic Programming

Project Structure

orbit/
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── app.js
│   ├── auth.js
│   ├── style.css
│   └── auth.css
│
├── backend/
│   ├── api.py
│   ├── app.py
│   ├── db.py
│   ├── schema.sql
│   ├── requirements.txt
│   │
│   └── ds/
│       ├── linked_list.py
│       ├── stack_queue.py
│       ├── tree.py
│       ├── graph.py
│       ├── searching.py
│       ├── sorting.py
│       └── algorithms.py
│
├── start.sh
└── README.md

Data Structures and Algorithms Implemented

Data Structure / Algorithm	Application
Linked List	Employee record storage
Stack	Undo operations and activity history
Queue	Employee onboarding process
Binary Search Tree	Organizing employee records
Graph	Organizational hierarchy
Linear Search	Searching employees by name
Binary Search	Searching employees by ID
Merge Sort	Sorting employee records
Quick Sort	Sorting employee records
BFS	Traversing organizational hierarchy
DFS	Exploring organizational relationships
Postfix Evaluation	Calculating bonus expressions
0/1 Knapsack	Training budget optimization

Installation and Setup

Prerequisites

Make sure you have installed:

* Python 3.9 or later
* MySQL Server 8.x
* MySQL Workbench (optional)
* Web browser
* Git (optional)

Step 1: Clone the Repository

git clone <your-repository-url>

Navigate to the project directory:

cd orbit

Step 2: Create the Database

Execute the SQL file:

mysql -h 127.0.0.1 -P 3306 -u root -p < backend/schema.sql

This creates the ems database and the required tables.

Step 3: Configure Database Connection

Set your database credentials:

export DB_HOST=127.0.0.1
export DB_PORT=3306
export DB_USER=ems
export DB_PASSWORD='your_mysql_password'
export DB_NAME=ems

Replace the password with your actual MySQL password.

Step 4: Install Backend Dependencies

Navigate to the backend directory:

cd backend

Create a virtual environment:

python3 -m venv .venv

Activate it:

source .venv/bin/activate

For Windows:

.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Step 5: Start the Backend Server

Run:

python api.py

The backend server will run at:

http://localhost:5000

Step 6: Start the Frontend

Open another terminal and navigate to the frontend directory:

cd frontend

Start the frontend server:

python3 -m http.server 5500

Open your browser and visit:

http://localhost:5500

You can now access the Orbit Employee Management System.

API Overview

The backend provides REST API endpoints for different application operations.

API Route	Description
/api/auth/*	Registration, login and authentication
/api/admin/*	Admin operations and user management
/api/employees/*	Employee management
/api/undo-stack/*	Undo history operations
/api/onboarding-queue/*	Onboarding queue management
Graph Routes	BFS and DFS operations
Search Routes	Employee searching
Sort Routes	Employee sorting
Expression Route	Postfix expression evaluation
Training Optimizer Route	Training budget optimization

Protected API requests require an authentication token in the Authorization header.

Authorization: Bearer YOUR_TOKEN

Running the Project Using Start Script

The project also includes a start.sh script to start both servers.

From the project root directory, execute:

chmod +x start.sh
./start.sh

The backend runs on port 5000, and the frontend runs on port 5500.

Project Objectives

* To develop a web-based Employee Management System.
* To implement fundamental Data Structures and Algorithms.
* To understand the practical applications of Linked Lists, Stacks, Queues, Trees and Graphs.
* To implement searching and sorting techniques.
* To integrate Python Flask with a MySQL database.
* To demonstrate how DSA concepts can solve real-world problems.

Academic Purpose

Orbit is developed as an academic project to demonstrate the practical implementation of Data Structures and Algorithms in a web-based application.

The project connects theoretical concepts with practical applications such as employee management, organizational hierarchy, onboarding, searching, sorting, undo operations, expression evaluation and budget optimization.

Future Enhancements

* Advanced employee analytics.
* Improved payroll management.
* Attendance tracking.
* Employee performance reports.
* Enhanced security and authentication.
* Cloud deployment and database hosting.

⸻
=======
# ORBIT-Employee-Management-System-
>>>>>>> 43c59bc6dda219f7a1d21c23391875b9c7123cbc
