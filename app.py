import json
import os
from threading import Lock

from flask import Flask, jsonify, request, send_from_directory

from add import add_todo
from delete import delete_todo
from read import find_todos
from update_todo import update_todo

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
    # 예: /api/todos?q=과제&status=active (둘 다 없으면 전체 목록)
    keyword = request.args.get("q", "")
    status = request.args.get("status", "all")
    with lock:
        return jsonify(find_todos(load_todos(), keyword, status))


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
def update_todo_api(todo_id):
    data = request.get_json(silent=True) or {}
    completed = data.get("completed")
    with lock:
        if find_todo(load_todos(), todo_id) is None:
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        try:
            # 수정·검사·저장은 update_todo.py가 처리한다. 보내지 않은 값은 그대로 둔다.
            todo = update_todo(
                todo_id,
                title=data.get("title"),
                description=data.get("description"),
                deadline=data.get("deadline"),
                completed=None if completed is None else bool(completed),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(todo)


@app.delete("/api/todos/<int:todo_id>")
def delete_todo_api(todo_id):
    with lock:
        todos = load_todos()
        # 삭제는 delete.py가 처리한다. 그 번호가 없으면 False를 돌려준다.
        if not delete_todo(todos, todo_id):
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        save_todos(todos)
        return "", 204


if __name__ == "__main__":
    app.run(debug=True, port=8000)
