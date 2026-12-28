from threading import Lock

from flask import Flask, jsonify, request, send_from_directory

from add import add_todo
from delete import delete_todo
from read import find_todos
from storage import load_todos, save_todos
from update import update_todo

app = Flask(__name__, static_folder="static")
lock = Lock()  # 여러 요청이 동시에 파일을 고치지 못하게 한다.

TEXT_FIELDS = {"title": "제목은", "description": "내용은", "deadline": "마감일자는"}


def check_types(data):
    """보낸 값의 종류가 맞는지 검사한다. 틀리면 오류 문장, 맞으면 None을 돌려준다."""
    if not isinstance(data, dict):
        return "요청 형식이 올바르지 않습니다."
    for key, name in TEXT_FIELDS.items():
        if data.get(key) is not None and not isinstance(data[key], str):
            return f"{name} 글자로 보내야 합니다."
    if data.get("completed") is not None and not isinstance(data["completed"], bool):
        return "완료 여부는 true 또는 false로 보내야 합니다."
    return None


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
    error = check_types(data)
    if error:
        return jsonify({"error": error}), 400
    with lock:
        todos = load_todos()
        try:
            ok = add_todo(
                todos,
                data.get("title") or "",
                data.get("description") or "",
                data.get("deadline") or "",
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        if not ok:
            return jsonify({"error": "제목을 입력해주세요."}), 400
        save_todos(todos)
        return jsonify(todos[-1]), 201


@app.patch("/api/todos/<int:todo_id>")
def update_api(todo_id):
    data = request.get_json(silent=True) or {}
    error = check_types(data)
    if error:
        return jsonify({"error": error}), 400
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
                completed=data.get("completed"),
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
