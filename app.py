from datetime import date, datetime
from itertools import count
import os

from flask import Flask, abort, flash, redirect, render_template, request, url_for


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

TASK_POINTS = {"Easy": 10, "Medium": 25, "Hard": 50}
DAILY_POINT_GOAL = 100

tasks = []
rewards = [
    {"id": 1, "name": "A cozy coffee", "emoji": "☕", "cost": 50},
    {"id": 2, "name": "Movie night", "emoji": "🎬", "cost": 100},
    {"id": 3, "name": "A new book", "emoji": "📚", "cost": 150},
]
redemption_history = []
point_balance = 0
task_ids = count(1)
reward_ids = count(4)


def find_task(task_id):
    task = next((item for item in tasks if item["id"] == task_id), None)
    if task is None:
        abort(404)
    return task


def find_reward(reward_id):
    reward = next((item for item in rewards if item["id"] == reward_id), None)
    if reward is None:
        abort(404)
    return reward


def today_points():
    today = date.today().isoformat()
    return sum(
        task["points"]
        for task in tasks
        if task["completed"] and task["completed_on"] == today
    )


@app.context_processor
def inject_header_data():
    earned_today = today_points()
    return {
        "point_balance": point_balance,
        "daily_points": earned_today,
        "daily_goal": DAILY_POINT_GOAL,
        "daily_progress": min(100, int(earned_today / DAILY_POINT_GOAL * 100)),
    }


@app.route("/")
def index():
    active_tasks = [task for task in tasks if not task["completed"]]
    completed_tasks = [task for task in tasks if task["completed"]]
    return render_template(
        "index.html",
        active_tasks=active_tasks,
        completed_tasks=completed_tasks,
        rewards=rewards[:3],
    )


@app.route("/tasks")
def task_list():
    active_tasks = [task for task in tasks if not task["completed"]]
    completed_tasks = [task for task in tasks if task["completed"]]
    return render_template(
        "tasks.html", active_tasks=active_tasks, completed_tasks=completed_tasks
    )


@app.route("/tasks/add", methods=["POST"])
def add_task():
    global task_ids

    title = request.form.get("title", "").strip()
    difficulty = request.form.get("difficulty", "")
    if not title or difficulty not in TASK_POINTS:
        flash("Enter a task title and choose a difficulty.", "warning")
        return redirect(url_for("task_list"))

    tasks.append(
        {
            "id": next(task_ids),
            "title": title,
            "difficulty": difficulty,
            "points": TASK_POINTS[difficulty],
            "completed": False,
            "completed_on": None,
        }
    )
    flash("Task added. You’ve got this!", "success")
    return redirect(url_for("task_list"))


@app.route("/tasks/<int:task_id>/edit", methods=["POST"])
def edit_task(task_id):
    task = find_task(task_id)
    title = request.form.get("title", "").strip()
    difficulty = request.form.get("difficulty", "")
    if not title or difficulty not in TASK_POINTS:
        flash("Enter a task title and choose a difficulty.", "warning")
        return redirect(url_for("task_list"))

    old_points = task["points"]
    task["title"] = title
    task["difficulty"] = difficulty
    task["points"] = TASK_POINTS[difficulty]
    if task["completed"] and task["completed_on"] == date.today().isoformat():
        global point_balance
        point_balance += task["points"] - old_points
    flash("Task updated.", "success")
    return redirect(url_for("task_list"))


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    global point_balance

    task = find_task(task_id)
    if task["completed"]:
        point_balance -= task["points"]
        task["completed"] = False
        task["completed_on"] = None
        flash("Task moved back to your list. Points deducted.", "info")
    else:
        point_balance += task["points"]
        task["completed"] = True
        task["completed_on"] = date.today().isoformat()
        flash("Task complete! Points added.", "success")
    return redirect(url_for("task_list"))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    global point_balance

    task = find_task(task_id)
    if task["completed"]:
        point_balance -= task["points"]
    tasks.remove(task)
    flash("Task deleted.", "info")
    return redirect(url_for("task_list"))


@app.route("/rewards", methods=["GET", "POST"])
def reward_shop():
    global reward_ids

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        emoji = request.form.get("emoji", "").strip()
        try:
            cost = int(request.form.get("cost", ""))
        except ValueError:
            cost = 0

        if not name or not emoji or cost <= 0:
            flash("Enter a reward name, emoji, and point cost above zero.", "warning")
        else:
            rewards.append(
                {"id": next(reward_ids), "name": name, "emoji": emoji, "cost": cost}
            )
            flash("Your custom reward has been added!", "success")
        return redirect(url_for("reward_shop"))

    return render_template("rewards.html", rewards=rewards)


@app.route("/rewards/<int:reward_id>/redeem", methods=["POST"])
def redeem_reward(reward_id):
    global point_balance

    reward = find_reward(reward_id)
    if point_balance < reward["cost"]:
        flash("You need more points before you can redeem that reward.", "warning")
        return redirect(url_for("reward_shop"))

    point_balance -= reward["cost"]
    redemption_history.insert(
        0,
        {
            "name": reward["name"],
            "emoji": reward["emoji"],
            "cost": reward["cost"],
            "redeemed_at": datetime.now().strftime("%b %d, %Y at %I:%M %p"),
        },
    )
    flash(f'{reward["name"]} redeemed. Enjoy!', "success")
    return redirect(url_for("history"))


@app.route("/history")
def history():
    return render_template("history.html", redemption_history=redemption_history)


if __name__ == "__main__":
    app.run(debug=True)
