from threading import Lock

from flask import Flask, jsonify, request, send_from_directory

from add import add_todo
from delete import delete_todo
from read import find_todos
from storage import load_todos, save_todos
from update import update_todo

app = Flask(__name__, static_folder="static")
lock = Lock()  # 여러 요청이 동시에 파일을 고치지 못하게 한다.


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/todos")
def read_api():
    # 예: /api/todos?q=과제&status=active (둘 다 없으면 전체 목록)
    keyword = request.args.get("q", "")
    status = request.args.get("status", "all")
    with lock:
        return jsonify(find_todos(load_todos(), keyword, status))


@app.post("/api/todos")
def add_api():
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
def update_api(todo_id):
    data = request.get_json(silent=True) or {}
    completed = data.get("completed")
    with lock:
        todos = load_todos()
        try:
            # 보내지 않은 값은 None이 되어 그대로 남는다.
            todo = update_todo(
                todos,
                todo_id,
                title=data.get("title"),
                description=data.get("description"),
                deadline=data.get("deadline"),
                completed=None if completed is None else bool(completed),
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        if todo is None:
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        save_todos(todos)
        return jsonify(todo)


@app.delete("/api/todos/<int:todo_id>")
def delete_api(todo_id):
    with lock:
        todos = load_todos()
        if not delete_todo(todos, todo_id):
            return jsonify({"error": "할 일을 찾을 수 없습니다."}), 404
        save_todos(todos)
        return "", 204


if __name__ == "__main__":
    app.run(debug=True, port=8000)
