import json
import os
from threading import Lock

from flask import Flask, jsonify, request, send_from_directory

from add import add_todo
from read import find_todos

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "todos.json")

app = Flask(__name__, static_folder="static")
lock = Lock()


def load_todos():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_todos(todos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def find_todo(todos, todo_id):
    return next((t for t in todos if t["id"] == todo_id), None)


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/todos")
def list_todos():
    keyword = request.args.get("q", "")
    status = request.args.get("status", "all")
    if status not in ("all", "active", "done"):
        status = "all"
    with lock:
        todos = load_todos()
    return jsonify({
        "todos": find_todos(todos, keyword, status),
        "total": len(todos),
        "remaining": sum(1 for t in todos if not t["completed"]),
    })


@app.post("/api/todos")
def create_todo():
    data = request.get_json(silent=True) or {}
    with lock:
        todos = load_todos()
        ok = add_todo(
            todos,
            data.get("title", ""),
            data.get("description", ""),
            data.get("deadline", ""),
        )
        if not ok:
            return jsonify({"error": "제목을 입력해주세요."}), 400
        save_todos(todos)
        return jsonify(todos[-1]), 201


@app.patch("/api/todos/<int:todo_id>")
def update_todo(todo_id):
    data = request.get_json(silent=True) or {}
    with lock:
        todos = load_todos()
        todo = find_todo(todos, todo_id)
        if todo is None:
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        if "title" in data:
            if not str(data["title"]).strip():
                return jsonify({"error": "제목을 입력해주세요."}), 400
            todo["title"] = str(data["title"]).strip()
        for key in ("description", "deadline"):
            if key in data:
                todo[key] = data[key]
        if "completed" in data:
            todo["completed"] = bool(data["completed"])
        save_todos(todos)
        return jsonify(todo)


@app.delete("/api/todos/<int:todo_id>")
def delete_todo(todo_id):
    with lock:
        todos = load_todos()
        todo = find_todo(todos, todo_id)
        if todo is None:
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        todos.remove(todo)
        save_todos(todos)
        return "", 204


if __name__ == "__main__":
    app.run(debug=True, port=8000)
