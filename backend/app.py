from api import app, seed_data, seed_admin_user, load_persisted_state  # noqa: F401  (re-exported for `python app.py`)

if __name__ == "__main__":
    print("Initializing Employee Management System...")

    try:
        import db
        db.ensure_schema()
        print("Database schema ready.")
        seed_data()
        print("Seed data checked (skipped if employees already exist).")
        seed_admin_user()
        print("Admin account checked (skipped if any user already exists).")
        load_persisted_state()
        print("Undo history and onboarding queue restored from database.")
    except Exception as e:
        print("WARNING: Could not initialize database.")
        print("Database error:", e)

    print("Starting Flask API...")
    print("API: http://127.0.0.1:5000")
    print("API Home: http://127.0.0.1:5000/api")

    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)