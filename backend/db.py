import os
import json
import mysql.connector

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_USER = os.environ.get("DB_USER", "ems")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "Zxcvbnm@123")
DB_NAME = os.environ.get("DB_NAME", "ems")


def get_connection(database=DB_NAME):
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=database,
    )


def ensure_schema():
    """
    Create the `ems` database and `employees` table if they don't exist yet.
    Safe to call on every startup — mirrors schema.sql.
    """

    
    conn = mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
    cursor.close()
    conn.close()

    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            name           VARCHAR(120) NOT NULL,
            department     VARCHAR(80)  NOT NULL,
            salary         DECIMAL(12, 2) NOT NULL DEFAULT 0,
            manager_id     INT NULL,
            training_cost  INT NOT NULL DEFAULT 1000,
            benefit        DECIMAL(6, 2) NOT NULL DEFAULT 5,
            FOREIGN KEY (manager_id) REFERENCES employees(id) ON DELETE SET NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            name           VARCHAR(120) NOT NULL,
            email          VARCHAR(190) NOT NULL UNIQUE,
            password_hash  VARCHAR(255) NOT NULL,
            token          VARCHAR(64) NULL,
            role           VARCHAR(20) NOT NULL DEFAULT 'employee',
            created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            user_id        INT NULL,
            user_name      VARCHAR(120) NULL,
            user_email     VARCHAR(190) NULL,
            action         VARCHAR(60) NOT NULL,
            details        VARCHAR(500) NULL,
            created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS undo_history (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            payload        TEXT NOT NULL,
            created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS onboarding_queue (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            payload        TEXT NOT NULL,
            created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()

  
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM information_schema.columns
        WHERE table_schema = %s AND table_name = 'users' AND column_name = 'role'
    """, (DB_NAME,))
    (has_role_column,) = cursor.fetchone()
    if not has_role_column:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'employee'
        """)
        conn.commit()
    cursor.close()
    conn.close()


def fetch_all_employees():
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, name, department, salary, manager_id, training_cost, benefit
            FROM employees
            ORDER BY id
        """)
        rows = cursor.fetchall()
        cursor.close()

        employees = []
        for row in rows:
            employees.append({
                "id": row["id"],
                "name": row["name"],
                "department": row["department"],
                "salary": float(row["salary"]),
                "manager_id": row["manager_id"],
                "training_cost": int(row["training_cost"]),
                "benefit": float(row["benefit"]),
            })
        return employees
    finally:
        conn.close()



def insert_employee(employee):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO employees
                (name, department, salary, manager_id, training_cost, benefit)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            employee.get("name", "Unnamed"),
            employee.get("department", "General"),
            float(employee.get("salary", 0)),
            employee.get("manager_id"),
            int(employee.get("training_cost", 1000)),
            float(employee.get("benefit", 5)),
        ))
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    finally:
        conn.close()




def delete_employee(employee_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def update_employee(employee_id, fields):
    if not fields:
        return

    allowed_fields = {
        "name", "department", "salary", "manager_id", "training_cost", "benefit"
    }

    updates = []
    values = []
    for field, value in fields.items():
        if field not in allowed_fields:
            continue
        updates.append(f"{field} = %s")
        if field == "salary":
            value = float(value)
        elif field == "training_cost":
            value = int(value)
        elif field == "benefit":
            value = float(value)
        values.append(value)

    if not updates:
        return

    values.append(employee_id)
    sql = f"UPDATE employees SET {', '.join(updates)} WHERE id = %s"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def create_user(name, email, password_hash, role="employee"):
    """Insert a new user. Raises mysql.connector.IntegrityError if the
    email is already taken (UNIQUE constraint)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password_hash, role))
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        return new_id
    finally:
        conn.close()


def get_user_by_email(email):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, name, email, password_hash, role
            FROM users
            WHERE email = %s
        """, (email,))
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def get_user_by_token(token):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, name, email, role
            FROM users
            WHERE token = %s
        """, (token,))
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def set_user_token(user_id, token):
    """Set (login) or clear (logout, pass token=None) a user's active token."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET token = %s WHERE id = %s", (token, user_id))
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def count_users():
    """Used by seed_admin_user() to decide whether any account exists yet."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        (count,) = cursor.fetchone()
        cursor.close()
        return count
    finally:
        conn.close()


def get_user_by_id(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, name, email, password_hash, role
            FROM users
            WHERE id = %s
        """, (user_id,))
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def list_users():
    """For the admin Team panel — never includes password_hash or token."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, name, email, role, created_at
            FROM users
            ORDER BY id
        """)
        rows = cursor.fetchall()
        cursor.close()
        for row in rows:
            row["created_at"] = row["created_at"].isoformat() if row["created_at"] else None
        return rows
    finally:
        conn.close()


def set_user_password(user_id, password_hash):
    """Overwrite a user's password hash — used for both self-service
    change-password and an admin resetting someone else's password.
    Does not touch the token; callers decide whether to also clear it."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (password_hash, user_id))
        conn.commit()
        cursor.close()
    finally:
        conn.close()




def log_audit(user_id, user_name, user_email, action, details=None):
    """Append one audit entry. Never raises — a logging failure shouldn't
    take down the request that triggered it, so callers can fire-and-forget."""
    try:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO audit_log (user_id, user_name, user_email, action, details)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, user_name, user_email, action, details))
            conn.commit()
            cursor.close()
        finally:
            conn.close()
    except Exception as e:
        print("WARNING: failed to write audit log entry:", e)


def fetch_audit_log(limit=200):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, user_id, user_name, user_email, action, details, created_at
            FROM audit_log
            ORDER BY id DESC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()
        cursor.close()
        for row in rows:
            row["created_at"] = row["created_at"].isoformat() if row["created_at"] else None
        return rows
    finally:
        conn.close()



def _persist_push(table, item):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            f"INSERT INTO {table} (payload) VALUES (%s)",
            (json.dumps(item, default=str),),
        )
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def _persist_remove(table, newest):
    """Remove the newest row (stack pop) or the oldest row (queue dequeue)."""
    agg = "MAX" if newest else "MIN"
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT {agg}(id) FROM {table}")
        (row_id,) = cursor.fetchone()
        if row_id is not None:
            cursor.execute(f"DELETE FROM {table} WHERE id = %s", (row_id,))
            conn.commit()
        cursor.close()
    finally:
        conn.close()


def _persist_load(table):
    """All saved items, oldest first."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT payload FROM {table} ORDER BY id ASC")
        rows = cursor.fetchall()
        cursor.close()
        return [json.loads(r[0]) for r in rows]
    finally:
        conn.close()


def save_undo_push(item):
    _persist_push("undo_history", item)


def save_undo_pop():
    _persist_remove("undo_history", newest=True)


def load_undo_history():
    return _persist_load("undo_history")


def save_queue_enqueue(item):
    _persist_push("onboarding_queue", item)


def save_queue_dequeue():
    _persist_remove("onboarding_queue", newest=False)


def load_onboarding_queue():
    return _persist_load("onboarding_queue")