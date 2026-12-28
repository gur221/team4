from datetime import datetime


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


def update_todo(todos, todo_id, title=None, description=None, deadline=None, completed=None):
    """번호로 할 일을 찾아 수정한다. 바꿀 값만 전달하면 된다.

    수정한 할 일을 돌려주고, 그 번호가 없으면 None을 돌려준다.
    제목이 비었거나 날짜가 잘못되면 ValueError가 난다.
    """
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        return None

    # 먼저 모두 검사한다. 하나라도 잘못되면 아무것도 바꾸지 않는다.
    changes = {}
    if title is not None:
        changes["title"] = check_title(title)
    if description is not None:
        changes["description"] = description.strip()
    if deadline is not None:
        changes["deadline"] = check_deadline(deadline)
    if completed is not None:
        changes["completed"] = completed

    todo.update(changes)
    return todo


if __name__ == "__main__":
    todos = [
        {"id": 1, "title": "장보기", "description": "우유, 계란",
         "deadline": "2027-01-05", "completed": False},
    ]

    print(todos)
    title = input("1번의 새 제목: ")

    try:
        update_todo(todos, 1, title=title)
        print("수정 완료")
    except ValueError as error:
        print(error)

    print(todos)
