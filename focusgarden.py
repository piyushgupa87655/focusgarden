#!/usr/bin/env python3
"""
FocusGarden — an offline study-session and revision tracker.

Features:
- Add study tasks with subject and due date.
- List tasks and mark them complete.
- Record focused study sessions.
- View a simple progress summary.

Uses only Python's standard library and stores data in focusgarden_data.json.
Run: python focusgarden.py
"""
import json
from datetime import date, datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("focusgarden_data.json")


def load_data():
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "tasks" in data and "sessions" in data:
                return data
        except (json.JSONDecodeError, OSError):
            print("Could not read saved data; starting with an empty workspace.")
    return {"tasks": [], "sessions": []}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def ask_date(prompt):
    raw = input(prompt).strip()
    if not raw:
        return ""
    try:
        return date.fromisoformat(raw).isoformat()
    except ValueError:
        print("Date must use YYYY-MM-DD. Due date left blank.")
        return ""


def add_task(data):
    title = input("Task name: ").strip()
    if not title:
        print("Task name cannot be empty.")
        return
    subject = input("Subject: ").strip() or "General"
    due = ask_date("Due date (YYYY-MM-DD, optional): ")
    data["tasks"].append({
        "id": max((t["id"] for t in data["tasks"]), default=0) + 1,
        "title": title,
        "subject": subject,
        "due": due,
        "done": False,
    })
    save_data(data)
    print("Task added.")


def list_tasks(data):
    if not data["tasks"]:
        print("\nNo tasks yet. Add one from the menu.")
        return
    print("\nYOUR STUDY TASKS")
    for task in data["tasks"]:
        status = "DONE" if task["done"] else "TODO"
        due = f" | due {task['due']}" if task["due"] else ""
        print(f"#{task['id']} [{status}] {task['subject']} — {task['title']}{due}")


def complete_task(data):
    list_tasks(data)
    try:
        task_id = int(input("\nTask number to mark complete: "))
    except ValueError:
        print("Please enter a number.")
        return
    for task in data["tasks"]:
        if task["id"] == task_id:
            task["done"] = True
            save_data(data)
            print("Great work — task completed!")
            return
    print("Task number not found.")


def log_session(data):
    subject = input("Subject studied: ").strip() or "General"
    try:
        minutes = int(input("Focused minutes (1–600): "))
        if not 1 <= minutes <= 600:
            raise ValueError
    except ValueError:
        print("Enter a whole number from 1 to 600.")
        return
    note = input("What did you cover? (optional): ").strip()
    data["sessions"].append({
        "date": datetime.now().strftime("%Y-%m-%d"),
        "subject": subject,
        "minutes": minutes,
        "note": note,
    })
    save_data(data)
    print(f"Logged {minutes} focused minutes.")


def show_summary(data):
    total = sum(s["minutes"] for s in data["sessions"])
    completed = sum(t["done"] for t in data["tasks"])
    pending = len(data["tasks"]) - completed
    print("\nFOCUSGARDEN SUMMARY")
    print(f"Tasks completed : {completed}")
    print(f"Tasks pending   : {pending}")
    print(f"Study sessions  : {len(data['sessions'])}")
    print(f"Total focus time: {total // 60}h {total % 60}m")
    if data["sessions"]:
        print("\nRecent sessions:")
        for session in data["sessions"][-5:][::-1]:
            print(f"- {session['date']} | {session['subject']} | "
                  f"{session['minutes']} min | {session['note']}")


def main():
    data = load_data()
    actions = {
        "1": add_task,
        "2": list_tasks,
        "3": complete_task,
        "4": log_session,
        "5": show_summary,
    }
    while True:
        print("\n🌱 FOCUSGARDEN")
        print("1. Add study task")
        print("2. View tasks")
        print("3. Complete a task")
        print("4. Log a focus session")
        print("5. Progress summary")
        print("0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            print("Your progress is saved. See you next session!")
            break
        action = actions.get(choice)
        if action:
            action(data)
        else:
            print("Choose one of the listed options.")


if __name__ == "__main__":
    main()
