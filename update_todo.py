"""투두 수정 기능 (로컬에서 혼자 사용)

투두 형태(팀 공통)
{
    "id": 1,                   # 번호 (투두를 구분하는 값, 수정 불가)
    "title": "장보기",          # 제목 (필수)
    "description": "우유, 계란",  # 내용 (비워도 됨)
    "deadline": "2027-01-05",     # 마감일자 (YYYY-MM-DD, 없으면 "")
    "completed": False         # 완료 여부
}
"""

import json
from datetime import datetime
from pathlib import Path

# 추가·삭제·조회 기능과 같은 파일을 써야 한다.
TODO_FILE = Path(__file__).with_name("todos.json")


def load_todos():
    if not TODO_FILE.exists():
        return []
    return json.loads(TODO_FILE.read_text(encoding="utf-8"))


def save_todos(todos):
    text = json.dumps(todos, ensure_ascii=False, indent=2)
    TODO_FILE.write_text(text, encoding="utf-8")


def find_todo(todos, todo_id):
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    raise ValueError(f"{todo_id}번 할 일을 찾을 수 없습니다.")


def check_title(title):
    title = title.strip()
    if not title:
        raise ValueError("제목을 입력해 주세요.")
    return title


def check_deadline(deadline):
    deadline = deadline.strip()
    if not deadline:
        return ""
    try:
        # 2027-1-5처럼 입력해도 2027-01-05로 맞춰 저장한다.
        return datetime.strptime(deadline, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValueError(
            "마감일자를 YYYY-MM-DD 형식의 올바른 날짜로 입력해 주세요."
        ) from None


def update_todo(todo_id, title=None, description=None, deadline=None, completed=None):
    """번호로 투두를 찾아 수정하고 저장한다. 바꿀 값만 전달하면 된다."""
    todos = load_todos()
    todo = find_todo(todos, todo_id)

    if title is not None:
        todo["title"] = check_title(title)
    if description is not None:
        todo["description"] = description.strip()
    if deadline is not None:
        todo["deadline"] = check_deadline(deadline)
    if completed is not None:
        todo["completed"] = completed

    # 위에서 오류가 나면 여기까지 오지 않으므로 파일은 그대로 남는다.
    save_todos(todos)
    return todo


def ask(label, current, check, can_clear=False):
    """새 값을 입력받는다. 그냥 Enter를 누르면 None(변경 없음)을 반환한다."""
    hint = ", 지우려면 -" if can_clear else ""
    while True:
        answer = input(f"{label} [{current or '없음'}{hint}]: ").strip()
        if not answer:
            return None
        if can_clear and answer == "-":
            return ""
        try:
            return check(answer)
        except ValueError as error:
            print(error)


def check_completed(answer):
    if answer.lower() not in ("y", "n"):
        raise ValueError("y 또는 n으로 입력해 주세요.")
    return answer.lower() == "y"


def edit_todo_menu():
    """콘솔에서 번호와 새 값을 입력받아 수정한다. 팀 메인 메뉴에서 호출한다."""
    try:
        todo_id = int(input("수정할 번호: "))
    except ValueError:
        print("번호는 숫자로 입력해 주세요.")
        return

    try:
        todo = find_todo(load_todos(), todo_id)
    except ValueError as error:
        print(error)
        return

    print("바꾸지 않을 항목은 그냥 Enter를 누르세요.")
    update_todo(
        todo_id,
        title=ask("제목", todo["title"], check_title),
        description=ask("내용", todo["description"], str, can_clear=True),
        deadline=ask("마감일자", todo["deadline"], check_deadline, can_clear=True),
        completed=ask(
            "완료 여부(y/n)", "y" if todo["completed"] else "n", check_completed
        ),
    )
    print(f"{todo_id}번 할 일을 수정했습니다.")


if __name__ == "__main__":
    edit_todo_menu()
