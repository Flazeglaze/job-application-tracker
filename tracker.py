import sqlite3
from datetime import date

DB_FILE = "applications.db"
STATUSES = ["Applied", "Interview", "Offer", "Rejected", "No response"]


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            date_applied TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied',
            source TEXT,
            notes TEXT
        )
    """)
    return conn


def add_application(conn):
    company = input("Company: ").strip()
    role = input("Role: ").strip()
    source = input("Where did you find it (Seek, LinkedIn, etc.)? ").strip()
    notes = input("Notes (optional): ").strip()
    if not company or not role:
        print("Company and role are required.")
        return
    conn.execute(
        "INSERT INTO applications (company, role, date_applied, source, notes) "
        "VALUES (?, ?, ?, ?, ?)",
        (company, role, date.today().isoformat(), source, notes),
    )
    conn.commit()
    print("Saved.")


def list_applications(conn):
    rows = conn.execute(
        "SELECT id, company, role, date_applied, status FROM applications "
        "ORDER BY date_applied DESC, id DESC"
    ).fetchall()
    if not rows:
        print("No applications yet.")
        return False
    for r in rows:
        print(f"{r['id']:>3} | {r['date_applied']} | {r['company']} - {r['role']} | {r['status']}")
    return True


def update_status(conn):
    if not list_applications(conn):
        return
    try:
        app_id = int(input("ID to update: "))
    except ValueError:
        print("Please enter a number.")
        return
    for i, s in enumerate(STATUSES, 1):
        print(f"{i}. {s}")
    try:
        choice = int(input("New status number: "))
        new_status = STATUSES[choice - 1]
    except (ValueError, IndexError):
        print("Invalid choice.")
        return
    cur = conn.execute("UPDATE applications SET status = ? WHERE id = ?", (new_status, app_id))
    conn.commit()
    print("Updated." if cur.rowcount else "No application with that ID.")


def summary(conn):
    total = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    if total == 0:
        print("No applications yet.")
        return
    print(f"\nTotal applications: {total}")

    print("\nBy status:")
    for r in conn.execute(
        "SELECT status, COUNT(*) AS n FROM applications GROUP BY status ORDER BY n DESC"
    ):
        print(f"  {r['status']}: {r['n']} ({r['n'] / total * 100:.0f}%)")

    print("\nReply rate by source (any reply, including rejections):")
    query = """
        SELECT COALESCE(NULLIF(source, ''), 'Unknown') AS src,
               COUNT(*) AS applied,
               SUM(CASE WHEN status NOT IN ('Applied', 'No response') THEN 1 ELSE 0 END) AS replies
        FROM applications
        GROUP BY src
        ORDER BY applied DESC
    """
    for r in conn.execute(query):
        print(f"  {r['src']}: {r['replies']} of {r['applied']} replied")


def main():
    conn = connect()
    actions = {
        "1": ("Add application", add_application),
        "2": ("List applications", list_applications),
        "3": ("Update status", update_status),
        "4": ("Summary", summary),
    }
    while True:
        print("\n--- Job Application Tracker ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("5. Quit")
        choice = input("Choose: ").strip()
        if choice == "5":
            break
        if choice in actions:
            actions[choice][1](conn)
        else:
            print("Please choose 1-5.")
    conn.close()


if __name__ == "__main__":
    main()