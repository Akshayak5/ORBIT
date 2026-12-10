import os
import secrets

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

import db

from ds.graph import Graph
from ds.searching import linear_search, binary_search
from ds.sorting import merge_sort, quick_sort
from ds.algorithms import (
    optimize_training_budget,
    optimize_training_budget_greedy,
    optimize_training_budget_backtracking,
)

# Data Structures
from ds.linked_list import LinkedList
from ds.stack_queue import Stack, Queue, evaluate_postfix
from ds.tree import BST





app = Flask(__name__)

# Allow the frontend running on port 5500 to access Flask
CORS(app)

DEFAULT_ADMIN_NAME = os.environ.get("ADMIN_SEED_NAME", "Admin")
DEFAULT_ADMIN_EMAIL = os.environ.get("ADMIN_SEED_EMAIL", "admin@gmail.com")
DEFAULT_ADMIN_PASSWORD = os.environ.get("ADMIN_SEED_PASSWORD", "Admin@123")



PUBLIC_API_PATHS = {
    "/api",
    "/api/init",
    "/api/auth/register",
    "/api/auth/login",
    "/api/auth/forgot-password",
}



ADMIN_ONLY_PATH_PREFIXES = (
    "/api/onboarding-queue",      # Hiring
    "/api/expression",            # Payroll — bonus calculator
    "/api/optimize/training-budget",  # Payroll — training budget optimizer
    "/api/admin",                 # Team management + audit log
)


def log_action(action, details=None, user=None):
    """Record one audit-log entry. `user` defaults to request.current_user
    (the logged-in caller); pass it explicitly for register, where the
    user didn't exist yet when the request came in."""
    user = user if user is not None else getattr(request, "current_user", None)
    db.log_audit(
        user.get("id") if user else None,
        user.get("name") if user else None,
        user.get("email") if user else None,
        action,
        details,
    )


@app.before_request
def require_auth():

   
    if request.method == "OPTIONS":
        return None

    if not request.path.startswith("/api/"):
        return None

    if request.path in PUBLIC_API_PATHS:
        return None

    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({
            "status": "error",
            "message": "Missing Authorization header — please log in"
        }), 401

    token = auth_header[len("Bearer "):].strip()

    user = db.get_user_by_token(token) if token else None

    if not user:
        return jsonify({
            "status": "error",
            "message": "Session expired or invalid — please log in again"
        }), 401

    # Available to any route via request.current_user, if needed later.
    request.current_user = user

    if user.get("role") != "admin" and request.path.startswith(ADMIN_ONLY_PATH_PREFIXES):
        return jsonify({
            "status": "error",
            "message": "Admins only — this area isn't available on your account"
        }), 403

    return None



undo_stack = Stack()

# Queue for employee onboarding
onboarding_queue = Queue()


def load_persisted_state():
    """Rebuild the undo stack and onboarding queue from the database.

    Rows come back oldest-first, so pushing/enqueueing in that order
    restores the exact same top-of-stack and front-of-queue.
    Call after db.ensure_schema() on startup.
    """
    global undo_stack, onboarding_queue

    undo_stack = Stack()
    for item in db.load_undo_history():
        undo_stack.push(item)

    onboarding_queue = Queue()
    for item in db.load_onboarding_queue():
        onboarding_queue.enqueue(item)




def get_employees():
    """
    Fetch employees from the database and pass them
    through a Linked List before returning them.

    This demonstrates the CLO1 linked-list requirement.
    """

    records = db.fetch_all_employees()

    linked_list = LinkedList()

    for record in records:
        linked_list.insert(record)

    return linked_list.traverse()


def build_graph(employees):
    """
    Build the company reporting hierarchy.

    manager_id -> employee id
    """

    graph = Graph()

    for employee in employees:
        graph.add_node(employee["id"])

    for employee in employees:
        manager_id = employee.get("manager_id")

        if manager_id is not None:
            graph.add_edge(manager_id, employee["id"])

    return graph


def seed_data():
    """
    Populate 6 demo employees with a manager hierarchy already wired up,
    but only if the table is currently empty. Safe to call on every
    startup — it's a no-op once real data exists.
    """

    if db.fetch_all_employees():
        return

    ceo_id = db.insert_employee({
        "name": "Ananya Rao", "department": "Engineering", "salary": 95000,
        "manager_id": None, "training_cost": 15000, "benefit": 9,
    })
    eng_lead_id = db.insert_employee({
        "name": "Rohan Mehta", "department": "Engineering", "salary": 78000,
        "manager_id": ceo_id, "training_cost": 12000, "benefit": 7,
    })
    marketing_lead_id = db.insert_employee({
        "name": "Priya Nair", "department": "Marketing", "salary": 72000,
        "manager_id": ceo_id, "training_cost": 8000, "benefit": 6,
    })
    db.insert_employee({
        "name": "Karthik Iyer", "department": "Engineering", "salary": 65000,
        "manager_id": eng_lead_id, "training_cost": 9000, "benefit": 8,
    })
    db.insert_employee({
        "name": "Sneha Kulkarni", "department": "Marketing", "salary": 60000,
        "manager_id": marketing_lead_id, "training_cost": 7000, "benefit": 5,
    })
    db.insert_employee({
        "name": "Vikram Singh", "department": "Sales", "salary": 68000,
        "manager_id": ceo_id, "training_cost": 10000, "benefit": 6,
    })


def seed_admin_user():
    """
    Create exactly one admin account on first startup, if no accounts
    exist yet at all.

    Self-registration (POST /api/auth/register) always creates
    "employee" accounts now — there's no field in that request that can
    grant admin. Without this, a fresh install would have no way to ever
    reach the admin-only pages (Hiring, Payroll & Training), since
    nothing could promote the first user. This seeded account is that
    one bootstrap path; every admin after it is created by an existing
    admin editing the `users` table directly (or a future admin-invite
    endpoint), not by anyone self-selecting the role.

    Safe to call on every startup — it's a no-op once any user exists.
    """

    if db.count_users():
        return

    password_hash = generate_password_hash(DEFAULT_ADMIN_PASSWORD)
    db.create_user(DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL, password_hash, "admin")




@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "success",
        "message": "Employee Management System API is running",
        "api": "/api"
    })


@app.route("/api", methods=["GET"])
def api_home():

    return jsonify({
        "status": "success",
        "message": "Employee Management System API",

        "endpoints": [
            "/api/auth/register",
            "/api/auth/login",
            "/api/auth/logout",
            "/api/auth/me",
            "/api/auth/forgot-password",

            "/api/admin/users",
            "/api/admin/users/<id>/reset-password",
            "/api/admin/audit-log",

            "/api/employees",

            "/api/undo-stack",
            "/api/undo-stack/pop",

            "/api/onboarding-queue",
            "/api/onboarding-queue/approve",

            "/api/expression/evaluate",

            "/api/graph/edges",
            "/api/graph/bfs/<id>",
            "/api/graph/dfs/<id>",

            "/api/tree/traversals",

            "/api/search/linear",
            "/api/search/binary",

            "/api/sort",

            "/api/optimize/training-budget"
        ]
    })




@app.route("/api/init", methods=["POST"])
def initialize_database():

    try:

        db.ensure_schema()

        return jsonify({
            "status": "success",
            "message": "Database and employees table are ready"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route("/api/auth/register", methods=["POST"])
def register():

    try:

        data = request.get_json(silent=True) or {}

        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

       
        role = "employee"

        if not name or not email or not password:
            return jsonify({
                "status": "error",
                "message": "Name, email, and password are all required"
            }), 400

        if len(password) < 8:
            return jsonify({
                "status": "error",
                "message": "Password must be at least 8 characters"
            }), 400

        if db.get_user_by_email(email):
            return jsonify({
                "status": "error",
                "message": "An account with that email already exists"
            }), 409

        password_hash = generate_password_hash(password)
        user_id = db.create_user(name, email, password_hash, role)

        token = secrets.token_hex(32)
        db.set_user_token(user_id, token)

        log_action("register", user={"id": user_id, "name": name, "email": email})

        return jsonify({
            "status": "success",
            "token": token,
            "user": {"id": user_id, "name": name, "email": email, "role": role}
        }), 201

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500



@app.route("/api/auth/login", methods=["POST"])
def login():

    try:

        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({
                "status": "error",
                "message": "Email and password are required"
            }), 400

        user = db.get_user_by_email(email)

        if not user or not check_password_hash(user["password_hash"], password):
            log_action("login_failed", details=f"email={email}", user=None)
            return jsonify({
                "status": "error",
                "message": "Incorrect email or password"
            }), 401

        token = secrets.token_hex(32)
        db.set_user_token(user["id"], token)

        log_action("login", user=user)

        return jsonify({
            "status": "success",
            "token": token,
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user.get("role", "employee"),
            }
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/auth/logout", methods=["POST"])
def logout():

    try:

        log_action("logout")

        db.set_user_token(request.current_user["id"], None)

        return jsonify({
            "status": "success",
            "message": "Logged out"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route("/api/auth/me", methods=["GET"])
def me():

    return jsonify({
        "status": "success",
        "user": request.current_user
    })




@app.route("/api/auth/forgot-password", methods=["POST"])
def forgot_password():

    try:

        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip().lower()
        new_password = data.get("new_password") or ""

        if not email or not new_password:
            return jsonify({
                "status": "error",
                "message": "email and new_password are both required"
            }), 400

        if len(new_password) < 8:
            return jsonify({
                "status": "error",
                "message": "New password must be at least 8 characters"
            }), 400

        target = db.get_user_by_email(email)

        # Don't reveal whether the email exists — same response either way.
        if not target:
            return jsonify({
                "status": "success",
                "message": "If that account exists, its password has been updated"
            })

        db.set_user_password(target["id"], generate_password_hash(new_password))

        # Any existing session for this account should not survive a
        # password reset triggered without knowing the old password.
        db.set_user_token(target["id"], None)

        log_action(
            "forgot_password_reset",
            details=f"target_user_id={target['id']} target_email={target['email']}",
            user=target
        )

        return jsonify({
            "status": "success",
            "message": "If that account exists, its password has been updated"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route("/api/admin/users", methods=["GET"])
def admin_list_users():

    try:

        return jsonify(db.list_users())

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/admin/users/<int:user_id>/reset-password", methods=["POST"])
def admin_reset_password(user_id):

    try:

        data = request.get_json(silent=True) or {}
        new_password = data.get("new_password") or ""

        if len(new_password) < 8:
            return jsonify({
                "status": "error",
                "message": "New password must be at least 8 characters"
            }), 400

        target = db.get_user_by_id(user_id)

        if not target:
            return jsonify({
                "status": "error",
                "message": "User not found"
            }), 404

        db.set_user_password(user_id, generate_password_hash(new_password))

        # Force the affected user to log in again with the new password.
        db.set_user_token(user_id, None)

        log_action(
            "admin_reset_password",
            details=f"target_user_id={user_id} target_email={target['email']}"
        )

        return jsonify({
            "status": "success",
            "message": f"Password reset for {target['email']}"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/admin/audit-log", methods=["GET"])
def admin_audit_log():

    try:

        limit = request.args.get("limit", "200")
        limit = max(1, min(int(limit), 1000))

        return jsonify(db.fetch_audit_log(limit))

    except ValueError:

        return jsonify({
            "status": "error",
            "message": "limit must be an integer"
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500



@app.route("/api/employees", methods=["GET"])
def employees():

    try:

        data = get_employees()

        return jsonify(data)

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ============================================================
# EMPLOYEES - GET ONE
# ============================================================

@app.route("/api/employees/<int:employee_id>", methods=["GET"])
def get_employee(employee_id):

    try:

        employees = get_employees()

        employee = next(
            (e for e in employees if e["id"] == employee_id),
            None
        )

        if employee is None:

            return jsonify({
                "status": "error",
                "message": "Employee not found"
            }), 404

        return jsonify(employee)

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route("/api/employees", methods=["POST"])
def create_employee():

    try:

        if request.current_user.get("role") != "admin":
            return jsonify({
                "status": "error",
                "message": "Admins only — this area isn't available on your account"
            }), 403

        data = request.get_json(silent=True) or {}

        if not data.get("name"):

            return jsonify({
                "status": "error",
                "message": "Employee name is required"
            }), 400

        employee = {
            "name": data.get("name"),
            "department": data.get("department", "General"),
            "salary": data.get("salary", 0),
            "manager_id": data.get("manager_id"),
            "training_cost": data.get("training_cost"),
            "benefit": data.get("benefit")
        }

        # Insert into database
        new_id = db.insert_employee(employee)

        employee["id"] = new_id

        # Save action to undo stack
        undo_item = {
            "action": "add",
            "employee": employee
        }
        undo_stack.push(undo_item)
        db.save_undo_push(undo_item)

        log_action("employee_create", details=f"id={new_id} name={employee['name']}")

        return jsonify({
            "status": "success",
            "message": "Employee created successfully",
            "id": new_id
        }), 201

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/employees/<int:employee_id>",
    methods=["PUT", "PATCH"]
)
def update_employee(employee_id):

    try:

        if request.current_user.get("role") != "admin":
            return jsonify({
                "status": "error",
                "message": "Admins only — this area isn't available on your account"
            }), 403

        data = request.get_json(silent=True) or {}

        if not data:

            return jsonify({
                "status": "error",
                "message": "No update data supplied"
            }), 400

        if "manager_id" in data and data["manager_id"] is not None:
            new_manager_id = data["manager_id"]

            if new_manager_id == employee_id:
                return jsonify({
                    "status": "error",
                    "message": "An employee can't report to themselves"
                }), 400

            # Walk up the proposed manager's chain — if we hit employee_id,
            # this assignment would create a reporting-structure cycle.
            employees_by_id = {e["id"]: e for e in get_employees()}
            cursor = employees_by_id.get(new_manager_id)
            seen = set()
            while cursor and cursor["id"] not in seen:
                seen.add(cursor["id"])
                if cursor["id"] == employee_id:
                    return jsonify({
                        "status": "error",
                        "message": "That would create a reporting loop — pick a manager outside this employee's own reporting chain"
                    }), 400
                cursor = employees_by_id.get(cursor.get("manager_id"))

        db.update_employee(employee_id, data)

        log_action("employee_update", details=f"id={employee_id} fields={list(data.keys())}")

        return jsonify({
            "status": "success",
            "message": "Employee updated successfully"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/employees/<int:employee_id>",
    methods=["DELETE"]
)
def delete_employee(employee_id):

    try:

      
        if request.current_user.get("role") != "admin":
            return jsonify({
                "status": "error",
                "message": "Admins only — this area isn't available on your account"
            }), 403

        # Get employee before deleting
        employees = get_employees()

        removed = next(
            (e for e in employees if e["id"] == employee_id),
            None
        )

        if removed is None:

            return jsonify({
                "status": "error",
                "message": "Employee not found"
            }), 404

        # Delete from database
        db.delete_employee(employee_id)

        # Store deleted employee for undo
        undo_item = {
            "action": "delete",
            "employee": removed
        }
        undo_stack.push(undo_item)
        db.save_undo_push(undo_item)

        log_action("employee_delete", details=f"id={employee_id} name={removed['name']}")

        return jsonify({
            "status": "success",
            "message": "Employee deleted successfully"
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route("/api/undo-stack", methods=["GET"])
def get_undo_stack():

    try:

        return jsonify(
            undo_stack.to_list()
        )

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/undo-stack/pop", methods=["POST"])
def pop_undo_stack():

    try:

        action = undo_stack.pop()

        if action is not None:
            db.save_undo_pop()

        if action is None:

            return jsonify({
                "status": "error",
                "message": "Nothing to undo"
            }), 400

        # Undo employee creation
        if action["action"] == "add":

            db.delete_employee(
                action["employee"]["id"]
            )

        # Undo employee deletion
        elif action["action"] == "delete":

            employee = dict(
                action["employee"]
            )

            # ID is generated again by SQL Server
            employee.pop("id", None)

            new_id = db.insert_employee(
                employee
            )

            employee["id"] = new_id

            action["employee"] = employee

        log_action("undo", details=f"action={action['action']} employee_id={action['employee'].get('id')}")

        return jsonify({
            "status": "success",
            "undone": action
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500





@app.route("/api/onboarding-queue", methods=["GET"])
def get_queue():

    try:

        return jsonify(
            onboarding_queue.to_list()
        )

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route(
    "/api/onboarding-queue",
    methods=["POST"]
)
def enqueue_candidate():

    try:

        data = request.get_json(silent=True) or {}

        candidate = {
            "name": data.get(
                "name",
                "Candidate"
            ),
            "role": data.get(
                "role",
                ""
            ),
            "salary": data.get("salary", 0),
            "manager_id": data.get("manager_id"),
            "training_cost": data.get("training_cost"),
            "benefit": data.get("benefit"),
        }

        onboarding_queue.enqueue(candidate)
        db.save_queue_enqueue(candidate)

        log_action("candidate_enqueue", details=f"name={candidate['name']} role={candidate['role']}")

        return jsonify(candidate), 201

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route(
    "/api/onboarding-queue/approve",
    methods=["POST"]
)
def approve_next_candidate():

    try:

        candidate = onboarding_queue.dequeue()

        if candidate is not None:
            db.save_queue_dequeue()

        if candidate is None:

            return jsonify({
                "status": "error",
                "message": "Queue is empty"
            }), 400

        employee = {
            "name": candidate["name"],
            "department": (
                candidate["role"]
                or "General"
            ),
            "salary": candidate.get("salary", 0),
            "manager_id": candidate.get("manager_id"),
            "training_cost": candidate.get("training_cost"),
            "benefit": candidate.get("benefit")
        }

        new_id = db.insert_employee(
            employee
        )

        employee["id"] = new_id

        log_action("candidate_approve", details=f"name={candidate['name']} new_employee_id={new_id}")

        return jsonify({
            "status": "success",
            "approved": candidate,
            "employee": employee
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/expression/evaluate",
    methods=["POST"]
)
def eval_expression():

    try:

        data = request.get_json(
            silent=True
        ) or {}

        expression = data.get(
            "expression",
            ""
        )

        if not expression:

            return jsonify({
                "status": "error",
                "message": "Expression is required"
            }), 400

        result = evaluate_postfix(
            expression
        )

        log_action("bonus_calculate", details=f"expression={expression} result={result}")

        return jsonify({
            "expression": expression,
            "result": result
        })

    except ValueError as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/graph/edges",
    methods=["GET"]
)
def graph_edges():

    try:

        employees = get_employees()

        graph = build_graph(
            employees
        )

        return jsonify(
            graph.as_edge_list()
        )

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/graph/bfs/<int:start_id>",
    methods=["GET"]
)
def graph_bfs(start_id):

    try:

        employees = get_employees()

        graph = build_graph(
            employees
        )

        result = graph.bfs(
            start_id
        )

        return jsonify(result)

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500



@app.route(
    "/api/graph/dfs/<int:start_id>",
    methods=["GET"]
)
def graph_dfs(start_id):

    try:

        employees = get_employees()

        graph = build_graph(
            employees
        )

        result = graph.dfs(
            start_id
        )

        return jsonify(result)

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




TREE_KEY_FUNCTIONS = {
    "id": lambda employee: employee["id"],
    "salary": lambda employee: float(employee["salary"]),
    # Keyed on (lowercased name, id) so two employees who happen to
    # share a name still get distinct BST keys instead of one
    # silently overwriting the other.
    "name": lambda employee: (employee["name"].strip().lower(), employee["id"]),
}


@app.route(
    "/api/tree/traversals",
    methods=["GET"]
)
def tree_traversals():

    try:

        key = request.args.get("key", "id")

        if key not in TREE_KEY_FUNCTIONS:
            return jsonify({
                "status": "error",
                "message": "key must be one of: id, salary, name"
            }), 400

        employees = get_employees()

        tree = BST.build_from(
            employees,
            key_fn=TREE_KEY_FUNCTIONS[key]
        )

        return jsonify({
            "status": "success",
            "key": key,
            "inorder": tree.inorder(),
            "preorder": tree.preorder(),
            "postorder": tree.postorder()
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/search/linear",
    methods=["GET"]
)
def search_linear():

    try:

        name = request.args.get(
            "name",
            ""
        ).strip()

        employees = get_employees()

        match, comparisons = linear_search(
            employees,
            lambda employee:
                name.lower()
                in employee["name"].lower()
        )

        return jsonify({
            "match": match,
            "comparisons": comparisons
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/search/binary",
    methods=["GET"]
)
def search_binary():

    try:

        employee_id = request.args.get(
            "id"
        )

        if employee_id is None:

            return jsonify({
                "status": "error",
                "message": "id is required"
            }), 400

        target = int(
            employee_id
        )

        employees = get_employees()

        # Binary search requires sorted records
        employees.sort(
            key=lambda employee:
                employee["id"]
        )

        match, comparisons = binary_search(
            employees,
            lambda employee:
                employee["id"],
            target
        )

        return jsonify({
            "match": match,
            "comparisons": comparisons
        })

    except ValueError:

        return jsonify({
            "status": "error",
            "message": "id must be an integer"
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500



@app.route(
    "/api/sort",
    methods=["GET"]
)
def sort_employees():

    try:

        algorithm = request.args.get(
            "algo",
            "merge"
        ).lower()

        key = request.args.get(
            "key",
            "id"
        ).lower()

        employees = get_employees()

        allowed_keys = {

            "id":
                lambda e: e["id"],

            "name":
                lambda e:
                    e["name"].lower(),

            "department":
                lambda e:
                    e["department"].lower(),

            "salary":
                lambda e:
                    -e["salary"],

            "training_cost":
                lambda e:
                    e["training_cost"],

            "benefit":
                lambda e:
                    e["benefit"]
        }

        if key not in allowed_keys:

            return jsonify({
                "status": "error",
                "message": (
                    "Invalid sort key. "
                    "Choose from: "
                    + ", ".join(
                        allowed_keys.keys()
                    )
                )
            }), 400

        key_fn = allowed_keys[key]

        if algorithm in (
            "merge",
            "merge_sort",
            "mergesort"
        ):

            sorted_records, stats = merge_sort(
                employees,
                key_fn
            )

            algorithm_name = "Merge"

        elif algorithm in (
            "quick",
            "quick_sort",
            "quicksort"
        ):

            sorted_records, stats = quick_sort(
                employees,
                key_fn
            )

            algorithm_name = "Quick"

        else:

            return jsonify({
                "status": "error",
                "message": (
                    "Invalid algorithm. "
                    "Use merge or quick."
                )
            }), 400

        return jsonify({

            "algorithm":
                algorithm_name,

            "key":
                key,

            "sorted":
                sorted_records,

            "stats":
                stats
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.route(
    "/api/optimize/training-budget",
    methods=["POST"]
)
def training_budget_optimizer():

    try:

        data = request.get_json(
            silent=True
        ) or {}

        if "budget" not in data:

            return jsonify({
                "status": "error",
                "message": "budget is required"
            }), 400

        budget = int(
            data["budget"]
        )

        if budget < 0:

            return jsonify({
                "status": "error",
                "message": "budget cannot be negative"
            }), 400

        algorithm = (data.get("algorithm") or "dp").strip().lower()

        algorithm_fns = {
            "dp": optimize_training_budget,
            "greedy": optimize_training_budget_greedy,
            "backtracking": optimize_training_budget_backtracking,
        }

        if algorithm not in algorithm_fns:
            return jsonify({
                "status": "error",
                "message": "Invalid algorithm. Use dp, greedy, or backtracking."
            }), 400

        employees = get_employees()

        result = algorithm_fns[algorithm](
            employees,
            budget
        )

        log_action("training_budget_optimize", details=f"budget={budget} algorithm={algorithm}")

        return jsonify(result)

    except ValueError:

        return jsonify({
            "status": "error",
            "message": "budget must be an integer"
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500




@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "status": "error",
        "message": "API endpoint not found"
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "status": "error",
        "message": "HTTP method not allowed"
    }), 405




if __name__ == "__main__":

    print(
        "Initializing Employee Management System..."
    )

    try:

        db.ensure_schema()

        print(
            "Database schema ready."
        )

        seed_data()

        print(
            "Seed data checked (skipped if employees already exist)."
        )

        seed_admin_user()

        load_persisted_state()

        print(
            "Undo history and onboarding queue restored from database."
        )

        print(
            f"Admin account checked (skipped if any user already exists; "
            f"default login if seeded: {DEFAULT_ADMIN_EMAIL})."
        )

    except Exception as e:

        print(
            "WARNING: Could not initialize database."
        )

        print(
            "Database error:",
            e
        )

    print(
        "Starting Flask API..."
    )

    print(
        "API: http://127.0.0.1:5000"
    )

    print(
        "API Home: http://127.0.0.1:5000/api"
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )