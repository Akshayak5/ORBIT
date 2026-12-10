<div align="center">

#  ORBIT

### Employee Management System

Orbit is a web-based Employee Management System that gives HR and admin teams one place to manage their workforce.
It covers employee records, onboarding, reporting lines, bonus calculations, and training planning.
Access is role-based, and every sensitive action is recorded in an audit log.
Every core feature runs on a hand-written data structure or algorithm, including a linked list, stack, queue, graph, binary search tree, and dynamic programming.
Data is stored in MySQL and loaded into these in-memory structures when the Flask backend starts, so changes survive restarts.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.x-4479A1?logo=mysql&logoColor=white)
![JavaScript](https://img.shields.io/badge/Frontend-Vanilla%20JS-F7DF1E?logo=javascript&logoColor=black)

</div>

---

## Overview

**Orbit** is a web-based Employee Management System that gives HR and admin teams a single, organized place to manage their workforce. It covers the full employee lifecycle: maintaining records, onboarding new hires, visualizing reporting lines, calculating bonuses, and planning training within a budget. Access is controlled through authenticated accounts and role-based permissions, and every sensitive action is written to an audit log.

What sets Orbit apart is how it is built. Instead of delegating work to database queries or language built-ins, each major feature is powered by a hand-written data structure or algorithm, and the interface makes that visible:

- **Records** live in a custom linked list.
- **Undo history** is a stack.
- **Hiring** is a first-in, first-out queue.
- **The org chart** is a graph explored with BFS and DFS.
- **Search and sort** use linear search, binary search, merge sort, and quick sort, with live performance statistics.
- **Training decisions** are solved with dynamic programming.

Employee records are persisted in **MySQL** and loaded into these in-memory structures when the Flask backend starts. Every change is written back to the database, so data, undo history, and the hiring queue all survive restarts, while day-to-day operations run against the fast in-memory structures.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Data Structures and Algorithms](#data-structures-and-algorithms)
- [Requirements](#requirements)
- [Setup and Installation](#setup-and-installation)
- [Configuration](#configuration)
- [API Overview](#api-overview)
- [Security](#security)
- [Limitations and Roadmap](#limitations-and-roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Features

### Authentication and Roles

- **Registration and login** — email and password accounts with an 8-character minimum password.
- **Secure password storage** — passwords are stored as Werkzeug hashes, never as plain text.
- **Token-based sessions** — the frontend keeps the login token in `localStorage` and sends it as `Authorization: Bearer <token>`.
- **Role-based access** — `employee` and `admin` roles. New registrations are always `employee`, and admin-only operations are enforced by the backend.
- **Session revocation** — logout and password resets invalidate the stored token.
- **Admin tools** — user management, admin-initiated password reset, and an audit-log view.

### Employee Directory

- **Full record management** — view, add, update, and delete employee records.
- **Name search** — linear search with live filtering as you type.
- **ID lookup** — binary search on a collection sorted by employee ID.
- **Sorting** — merge sort or quick sort, with comparison and operation statistics shown for each run.
- **Tree view** — a binary search tree built on the selected key, with in-order, pre-order, and post-order traversals.

### Organization Chart

- **Reporting graph** — manager-to-report relationships drawn as a graph.
- **Traversal** — animated BFS (level by level) and DFS (full chain) from any manager.

### Hiring and Activity

- **Onboarding pipeline** — candidates are queued and approved strictly in the order they applied.
- **Undo** — reversible operations are tracked on a stack, and the latest add or delete can be undone.

### Payroll and Training

- **Bonus calculator** — evaluates postfix arithmetic expressions with a stack-based evaluator against real salaries.
- **Training optimizer** — a 0/1 knapsack dynamic-programming approach selects the best employees to train within a fixed budget.

### Dashboard and Audit

- **Dashboard** — headcount, average salary, pending hires, department breakdown, and recent activity.
- **Audit log** — records registration, login attempts, logout, password resets, employee changes, undo, hiring actions, bonus calculations, and training optimizations.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript (vanilla) |
| Backend | Python, Flask, Flask-CORS |
| Database | MySQL |
| Database driver | `mysql-connector-python` |
| Authentication | Werkzeug password hashing and bearer tokens |
| Algorithms | Linear search, binary search, merge sort, quick sort, BFS, DFS, postfix evaluation, dynamic programming |

## Project Structure

```text
orbit/
├── frontend/
│   ├── index.html          # Main application interface
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   ├── app.js              # Main frontend logic and API calls
│   ├── auth.js             # Login/registration logic
│   ├── style.css           # Main application styles
│   └── auth.css            # Authentication page styles
│
├── backend/
│   ├── api.py              # Flask application and REST API routes
│   ├── app.py              # Entry point (schema, seed data, server start)
│   ├── db.py               # MySQL connection and persistence functions
│   ├── schema.sql          # Database and table definitions
│   ├── requirements.txt    # Python dependencies
│   └── ds/
│       ├── linked_list.py  # Custom singly linked list
│       ├── stack_queue.py  # Custom stack, queue, postfix evaluation
│       ├── tree.py         # Binary search tree and traversals
│       ├── graph.py        # Graph, BFS and DFS
│       ├── searching.py    # Linear and binary search
│       ├── sorting.py      # Merge sort and quick sort
│       └── algorithms.py   # Training-budget optimization
│
├── start.sh                # Starts backend and frontend together
└── README.md
```

## Data Structures and Algorithms

| Application feature | Data structure / algorithm | Purpose |
|---|---|---|
| Employee storage in memory | Singly linked list | Stores and traverses employee records |
| Undo and recent activity | Stack | Last-in, first-out history operations |
| Candidate onboarding | Queue | First-in, first-out candidate processing |
| Employee lookup / tree view | Binary search tree (BST) | Organizes records by a selected key and supports traversals |
| Organization chart | Graph (adjacency list) | Represents manager-to-employee relationships |
| Name search | Linear search | Sequential substring match on names |
| ID search | Binary search | Fast lookup in a collection sorted by ID |
| Directory sorting | Merge sort and quick sort | Sorts records and reports operation statistics |
| Bonus expression | Stack / postfix evaluation | Evaluates arithmetic expressions in postfix form |
| Training allocation | Dynamic programming (0/1 knapsack) | Selects training options within a fixed budget |

---

## Requirements

- **Python** 3.9 or later
- **MySQL Server** 8.x or a compatible installation
- **A modern web browser**
- **pip** for installing Python packages

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Akshayak5/ORBIT-Employee-Management-System.git
cd orbit
```

### 2. Create the MySQL database

The schema file creates the `ems` database and the required tables (`employees`, `users`, `audit_log`, `undo_history`, and `onboarding_queue`):

```bash
mysql -h 127.0.0.1 -P 3306 -u root -p < backend/schema.sql
```

The backend also applies the schema automatically on startup.

### 3. Configure the database connection

```bash
export DB_HOST=127.0.0.1
export DB_PORT=3306
export DB_USER=ems
export DB_PASSWORD='your_mysql_password'
export DB_NAME=ems
```

The configured MySQL user needs permission to create and use the database and tables.

### 4. Install backend dependencies

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Start the backend

```bash
python app.py
```

The API runs at `http://localhost:5000`.

### 6. Start the frontend

In a second terminal:

```bash
cd frontend
python3 -m http.server 5500
```

Open `http://localhost:5500` and sign in.

### Quick start with the helper script

From the project root:

```bash
chmod +x start.sh
./start.sh
```

This starts the API on port `5000` and the frontend on port `5500`. Stop both with `Ctrl+C`.

### First run

- **Sample data** — six sample employees with a manager hierarchy are created, only if the employee table is empty.
- **Bootstrap admin** — one admin account is created, only if no users exist yet.

## Configuration

All settings are environment variables.

- **`DB_HOST`** — MySQL host. Default `127.0.0.1`.
- **`DB_PORT`** — MySQL port. Default `3306`.
- **`DB_USER`** — MySQL user.
- **`DB_PASSWORD`** — MySQL password.
- **`DB_NAME`** — Database name. Default `ems`.
- **`ADMIN_SEED_NAME`** — Bootstrap admin name. Default `Admin`.
- **`ADMIN_SEED_EMAIL`** — Bootstrap admin email. Default `admin@gmail.com`.
- **`ADMIN_SEED_PASSWORD`** — Bootstrap admin password. Default `Admin@123`.

> **Important:** override the `ADMIN_SEED_*` values before first startup, or change the admin password right after signing in. Never commit real credentials to source control.

The frontend calls the API at `http://localhost:5000/api`, set at the top of `frontend/app.js`.

## API Overview

The Flask backend exposes REST endpoints under `/api`.

| Route group | Purpose |
|---|---|
| `/api/auth/*` | Register, log in, log out, current user, and password reset |
| `/api/admin/*` | User management, admin password reset, and audit-log access |
| `/api/employees/*` | List, view, create, update, and delete employee records |
| `/api/undo-stack/*` | View and pop undo history |
| `/api/onboarding-queue/*` | View and process the hiring queue |
| `/api/graph/*` | Organization edges and BFS/DFS traversals |
| `/api/search/*`, `/api/sort` | Employee search and sorting |
| `/api/tree/traversals` | BST in-order, pre-order, and post-order traversals |
| `/api/expression/evaluate` | Evaluate a postfix arithmetic expression |
| `/api/optimize/training-budget` | Calculate a training selection within a budget |

Protected requests must include the bearer token returned by the login endpoint:

```http
Authorization: Bearer YOUR_TOKEN
```

For exact request fields and response formats, see `backend/api.py` and the calls in `frontend/app.js`.

## Security

- **Authentication required** — every `/api/*` route needs a valid token, except register, login, forgot-password, and the API index.
- **Backend-enforced roles** — admin-only routes (hiring, bonus calculator, training optimizer, admin tools) are blocked server-side. Hiding a navigation item in the UI is a convenience, not the security boundary.
- **No self-service admin** — registration ignores any `role` in the request. Promote an admin by changing the `role` column in the `users` table.
- **Audit trail** — sensitive actions are logged with the user, action, details, and timestamp.

## Limitations and Roadmap

Orbit is a working single-team application. Before production use, the following should be addressed:

- **Verified password reset** — forgot-password resets using an email address alone. It should require an emailed link or one-time code.
- **Token lifecycle** — sessions have no expiry or refresh, and login attempts are not rate limited.
- **Deployment configuration** — the API URL, ports, and CORS settings are set for local development.
- **Multi-tenancy** — one company per deployment.
- **Admin management** — an in-app flow for inviting and promoting admins.
- **Testing and operations** — automated tests, CI, and production deployment hardening.

## Future Enhancements

- **Email-verified password reset** — send a secure reset link or one-time code.
- **Token expiry and refresh** — time-limited sessions with login rate limiting.
- **Admin invitations** — invite and promote admins from within the app.
- **Reporting and exports** — download employee, payroll, and audit data as CSV or PDF.
- **Automated testing and CI** — unit tests for the data structures and API tests in a CI pipeline.
- **Containerized deployment** — Docker Compose setup for the backend, frontend, and database.

## Author

**Akshaya K**
