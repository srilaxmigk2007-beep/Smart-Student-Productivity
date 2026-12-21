
from flask import Flask, render_template, request, redirect
import sqlite3
app = Flask(__name__)
def get_db_connection():
    conn = sqlite3.connect("productivity.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            study_date TEXT NOT NULL,
            duration INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# DASHBOARD
@app.route("/")
def home():
    conn = get_db_connection()

    total_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]

    pending_tasks = total_tasks - completed_tasks

    progress = 0
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)

    conn.close()

    return render_template(
        "index.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress
    )

    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task["completed"])
    pending_tasks = total_tasks - completed_tasks

    progress = 0
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)

    return render_template(
        "index.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress
    )


# TASKS PAGE
@app.route("/tasks", methods=["GET", "POST"])
def tasks_page():

    conn = get_db_connection()

    if request.method == "POST":
        task_name = request.form.get("task")

        if task_name:
            conn.execute(
                "INSERT INTO tasks (name) VALUES (?)",
                (task_name,)
            )
            conn.commit()

        conn.close()
        return redirect("/tasks")

    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("tasks.html", tasks=tasks)


# COMPLETE TASK
@app.route("/complete/<int:task_id>")
def complete(task_id):

    conn = get_db_connection()

    conn.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")

    if 0 <= task_id < len(tasks):
        tasks[task_id]["completed"] = True

    return redirect("/tasks")


# DELETE TASK
@app.route("/delete-task/<int:task_id>")
def delete_task(task_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")


# STUDY PLANNER
@app.route("/planner", methods=["GET", "POST"])
def planner():

    conn = get_db_connection()

    if request.method == "POST":

        subject = request.form.get("subject")
        study_date = request.form.get("study_date")
        duration = request.form.get("duration")

        if subject and study_date and duration:
            conn.execute(
                """INSERT INTO study_sessions
                (subject, study_date, duration)
                VALUES (?, ?, ?)""",
                (subject, study_date, duration)
            )
            conn.commit()

        conn.close()
        return redirect("/planner")

    study_sessions = conn.execute(
        "SELECT * FROM study_sessions ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "planner.html",
        study_sessions=study_sessions
    )


# DELETE STUDY SESSION
@app.route("/delete-study/<int:session_id>")
def delete_study(session_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM study_sessions WHERE id = ?",
        (session_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/planner")


# PROGRESS PAGE
@app.route("/progress")
def progress_page():

    conn = get_db_connection()

    total_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]

    pending_tasks = total_tasks - completed_tasks

    progress = 0
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)

    conn.close()

    return render_template(
        "progress.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress
    )


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
