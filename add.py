from update import check_deadline


def add_todo(todos, title, description, deadline):
    """할 일을 추가한다. 제목이 비었으면 False를 돌려준다.

    마감일은 변경 기능과 같은 규칙으로 검사해 YYYY-MM-DD로 맞춘다.
    날짜가 잘못되면 ValueError가 난다.
    """
    if not title.strip():
        return False

    deadline = check_deadline(deadline)

    new_id = max((todo["id"] for todo in todos), default=0) + 1

    todo = {
        "id": new_id,
        "title": title.strip(),
        "description": description.strip(),
        "deadline": deadline,
        "completed": False
    }

    todos.append(todo)

    return True

if __name__ == "__main__":
    todos = []

    title = input("제목: ")
    description = input("내용: ")
    deadline = input("마감일자: ")

    try:
        if add_todo(todos, title, description, deadline):
            print("추가 완료")
        else:
            print("제목을 입력해주세요.")
    except ValueError as error:
        print(error)

    print(todos)